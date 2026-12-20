"""Verify isolated D1/D2/D3 conversion and HK grid against public records."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from tqdm import tqdm
from fea.io import prepare_cli, start_run, write_json
from fea.data.d3_shells import load_d3
from fea.geometry.normalize import normalize
from fea.geometry.unit import Unit
from phase07_evaluability import evaluate_empty

out = Path("results/r1")


def verify(frozen, rebuilt, fields, label):
    """Compare every frozen key with a unique regenerated row."""
    a, b = [x.set_index("unit_key") for x in (frozen, rebuilt)]
    assert a.index.is_unique and b.index.is_unique
    ok = pd.DataFrame({"key": a.index.isin(b.index)}, index=a.index)
    b = b.reindex(a.index)
    for k in fields.split():
        if k.endswith("_m2"):
            ok[k] = np.isclose(a[k], b[k], atol=1e-6, rtol=0, equal_nan=True)
        else:
            ok[k] = a[k].eq(b[k]).fillna(False) | (a[k].isna() & b[k].isna())
    ok["matched"] = ok.all(axis=1)
    ok["source"] = a.index.str[:2] if label != "hk" else "HK"
    report = ok.groupby("source").sum()
    report["frozen"] = ok.groupby("source").size()
    report["hashes_available"] = (
        a.geometry_hash.notna().groupby(ok.source).sum() if "geometry_hash" in a else 0
    )
    report["rate"] = report.matched / report.frozen
    report["config_hash"] = digest
    report.to_csv(out / f"match_{label}.csv")
    print(report.to_string())
    return set(ok.index[ok.matched])


def shells():
    c["shells_D3"]["areas_m2"] = list(range(8, 21))
    records = []
    for u in tqdm(load_d3(c), total=390):
        u = normalize(u)
        p = u.meta["parameters"]
        records.append(
            dict(
                unit_key=u.unit_key,
                area_m2=p["gross_area_m2"],
                nia_m2=u.interior.area,
                shape="|".join(
                    str(p[k]) for k in ("aspect_ratio", "entrance_position", "window_position")
                ),
                evaluable=evaluate_empty(u)["evaluable"],
                unit=u.to_dict(),
            )
        )
    df = pd.DataFrame(records)
    matched = verify(
        pd.read_csv("results/scenario_hk/frozen_shells.csv"), df, "area_m2 nia_m2 shape evaluable", "hk"
    )
    cases = pd.read_csv("results/g3_review/hong_kong/cases.csv")
    for group in [cases, pd.read_csv("results/g3_review_k3/hk_kit_cases.csv")]:
        ref = df.set_index("unit_key")
        assert group.validator_pass.all() and set(group.unit_key) == matched
        assert np.allclose(group.nia_m2, group.unit_key.map(ref.nia_m2), atol=1e-6, rtol=0)
        assert group["shape"].eq(group.unit_key.map(ref["shape"])).all()
    for row in df.itertuples():
        if row.unit_key in matched:
            write_json(root / "hk" / (row.unit_key.replace(":", "_") + ".json"), row.unit)


def corpus():
    frozen = pd.read_csv("results/corpus/corpus_units.csv", low_memory=False)
    built = pd.read_csv(root / "results/corpus/corpus_units.csv", low_memory=False)
    fields = "source group_id nia_m2 furnishable_area_m2 n_rooms exclude_reason include geometry_hash"
    keys = verify(frozen, built, fields, "corpus")
    sample = pd.read_csv("results/corpus/expA_sample.csv")
    assert set(built[built.in_expA_sample].unit_key) == set(sample.unit_key)
    keys &= verify(sample, built[built.in_expA_sample], fields, "sample")
    e = pd.read_csv("results/expA/evaluability.csv")
    f = pd.read_csv("results/expA_f1/sample.csv")
    sol = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    assert (sol.source == sol.unit_key.str[:2]).all()
    assert sol.validator_pass.all() and not sol.duplicated(["unit_key", "household", "strategy"]).any()
    assert sol.groupby("unit_key").size().eq(12).all()
    assert set(sol.unit_key) == set(f.unit_key) == set(e[e.evaluable].unit_key)
    assert set(e.unit_key) == set(sample.unit_key)
    keys &= verify(e, built, "source nia_m2", "screen")
    prod = verify(f, built, "source nia_m2", "production")
    keys &= prod | set(e[~e.evaluable].unit_key)
    assert np.allclose(sol.nia_m2, sol.unit_key.map(f.set_index("unit_key").nia_m2), atol=1e-6, rtol=0)
    x = pd.read_parquet(
        root / "data/processed/corpus_units.parquet", columns=["unit_key", "unit_json"]
    ).set_index("unit_key")
    rows = []
    for row in tqdm(e[e.unit_key.isin(keys)].itertuples(), total=len(keys)):
        u = Unit.from_dict(json.loads(x.at[row.unit_key, "unit_json"]))
        result = evaluate_empty(u)
        same = result["reason"] == row.reason and result["evaluable"] == row.evaluable
        rows.append(
            dict(
                unit_key=u.unit_key,
                source=u.source,
                matched=same,
                reason=result["reason"],
                config_hash=digest,
            )
        )
        if same:
            write_json(root / "verified" / (u.unit_key.replace(":", "_") + ".json"), u.to_dict())
    pd.DataFrame(rows).to_csv(out / "rescreen.csv", index=False)


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("mode", choices=["hk", "corpus"])
    args = p.parse_args()
    root = args.root
    c, digest, _ = start_run(args, "18_verify")
    if not args.dry_run:
        (shells if args.mode == "hk" else corpus)()
