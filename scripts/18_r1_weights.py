"""Apply dimension weights to validated per-demand losses on fixed HK layouts."""

import json
from pathlib import Path
from importlib import import_module
import numpy as np
import pandas as pd
from tqdm import tqdm
from fea.io import prepare_cli, start_run

dims = import_module("18_r1_hk").dims
out = Path("results/r1")


def main(root, seed, digest):
    cases = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ]
    )
    keys = ["unit_key", "household", "strategy"]
    x = pd.DataFrame(
        [r for f in tqdm(sorted((root / "logs/hk2").glob("*.json"))) for r in json.loads(f.read_text())]
    )
    assert set(map(tuple, x[keys].values)) == set(map(tuple, cases[keys].values))
    x.to_csv(out / "m2_slots.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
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
            if label == "equal":
                diff = score - old.fciq.to_numpy()
                agreement.append(
                    dict(
                        h=h[:2],
                        strategy=s,
                        n=len(units),
                        mae=abs(diff).mean(),
                        signed=diff.mean(),
                        equal=(abs(diff) < 1e-8).mean(),
                        frozen=(old.fciq >= 0.95).mean(),
                        rerun=(score >= 0.95).mean(),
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
                    adequate=(score >= 0.95).mean(),
                    config_hash=digest,
                )
            )
    pd.DataFrame(rows).to_csv(out / "m2.csv", index=False)
    pd.DataFrame(agreement).to_csv(out / "m2_agreement.csv", index=False)


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    a = p.parse_args()
    c, digest, _ = start_run(a, "18_weights")
    if not a.dry_run:
        main(a.root, c["seed"], digest)
