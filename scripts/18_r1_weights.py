"""Apply dimension weights to validated per-demand losses on fixed HK layouts."""

import json
from pathlib import Path
from importlib import import_module
import numpy as np
import pandas as pd
from tqdm import tqdm
from fea.io import prepare_cli, start_run
from phase07_statistics import adequate_crossing

firth = import_module("17_r1_stats").firth

dims = import_module("18_r1_hk").dims
out = Path("results/r1")


def main(root, seed, digest, summaries_only=False):
    """Reduce either the published slots or the original validator traces."""
    cases = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ]
    )
    keys = ["unit_key", "household", "strategy"]
    if summaries_only:
        x = pd.read_csv(out / "m2_slots.csv.gz", float_precision="round_trip", low_memory=False)
    else:
        x = pd.DataFrame(
            [
                r
                for f in tqdm(sorted((root / "logs/hk2").glob("*.json")))
                for r in json.loads(f.read_text())
            ]
        )
    assert set(map(tuple, x[keys].values)) == set(map(tuple, cases[keys].values))
    assert not x.duplicated(keys + ["variant", "slot", "demand"]).any()
    assert x[keys].drop_duplicates().shape[0] == len(cases) == 5070
    if not summaries_only:
        x.to_csv(out / "m2_slots.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    sensitivity(x, cases, seed, digest)


def sensitivity(x, cases, seed, digest):
    """Repeat from the published per-demand table without layout archives."""
    golden = pd.read_csv("results/g3_review_k3/hk_scenario_summary.csv").set_index(
        ["household", "strategy"]
    )
    rng = np.random.default_rng(seed)
    weights = {"equal": np.ones(6)}
    for i in range(6):
        for f in [0.5, 1.5]:
            w = np.ones(6)
            w[i] = f
            weights[f"dim{i+1}_{f}"] = w
    weights.update({f"draw{i}": w * 6 for i, w in enumerate(rng.dirichlet(np.ones(6), 100))})
    rows = []
    agreement = []
    for (h, s), g in x.groupby(["household", "strategy"]):
        loss = g[dims].to_numpy()
        credit = g.credit.to_numpy()
        ids, units = pd.factorize(g.unit_key)
        old = cases[(cases.household == h) & (cases.strategy == s)].set_index("unit_key").loc[units]
        for label, w in weights.items():
            score = np.bincount(ids, weights=credit * np.maximum(0, 1 - (loss * w).max(axis=1)))
            adequate = score >= 0.95 - 1e-9
            area = old.area_m2.to_numpy(float)
            ml = adequate_crossing(area, adequate)
            a, b = firth(area, adequate.astype(float))
            v = -a / b if b > 0 and adequate.min() != adequate.max() else np.nan
            crossing = v if area.min() <= v <= area.max() else np.nan
            if label == "equal":
                diff = score - old.fciq.to_numpy()
                assert np.max(abs(diff)) < 1e-8
                assert np.array_equal(adequate, old.fciq.to_numpy() >= 0.95 - 1e-9)
                origin = "S2_catalogue_optimized" if s == "S2_kit" else s
                original = golden.loc[(h, origin)]
                assert abs(adequate.mean() - original.adequate_share) < 1e-9
                if pd.isna(original.a_min):
                    assert ml["a_min_m2"] is None
                else:
                    assert abs(ml["a_min_m2"] - original.a_min) < 1e-7
                agreement.append(
                    dict(
                        h=h[:2],
                        strategy=s,
                        n=len(units),
                        mae=abs(diff).mean(),
                        signed=diff.mean(),
                        equal=(abs(diff) < 1e-8).mean(),
                        frozen=(old.fciq >= 0.95 - 1e-9).mean(),
                        rerun=adequate.mean(),
                        config_hash=digest,
                    )
                )
            rows.append(
                dict(
                    h=h[:2],
                    strategy=s,
                    scenario=label,
                    n=len(units),
                    **dict(zip(dims, w)),
                    mean=score.mean(),
                    adequate=adequate.mean(),
                    supported=np.isfinite(crossing),
                    firth=crossing,
                    original_mle=ml["a_min_m2"],
                    mle_status=ml["status"],
                    config_hash=digest,
                )
            )
    data = pd.DataFrame(rows)
    data.to_csv(out / "m2.csv", index=False)
    data["family"] = data.scenario.str.extract(r"^([a-z]+)")[0]
    summary = (
        data.groupby(["h", "strategy", "family"])
        .agg(
            settings=("scenario", "size"),
            n=("n", "first"),
            min_share=("adequate", "min"),
            max_share=("adequate", "max"),
            supported=("firth", "count"),
            min_crossing=("firth", "min"),
            max_crossing=("firth", "max"),
            min_mean=("mean", "min"),
            max_mean=("mean", "max"),
        )
        .reset_index()
    )
    summary.assign(config_hash=digest).to_csv(out / "m2_ranges.csv", index=False)
    pd.DataFrame(agreement).to_csv(out / "m2_agreement.csv", index=False)


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    p.add_argument(
        "--summaries-only", action="store_true", help="Use the published per-demand table"
    )
    a = p.parse_args()
    c, digest, _ = start_run(a, "18_weights")
    if not a.dry_run:
        main(a.root, c["seed"], digest, a.summaries_only)
