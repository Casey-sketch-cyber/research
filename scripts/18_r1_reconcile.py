"""Audit frozen geometry separately from the public rebuild, before allocation."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gzip
import json

import numpy as np
import pandas as pd
from tqdm import tqdm
from fea.corpus import geometry_hash
from fea.geometry.raster import rasterize
from fea.geometry.unit import Unit
from fea.io import prepare_cli, start_run, write_json
from phase07_evaluability import evaluate_empty

out = Path("results/r1")
metrics = ["nia_m2", "furnishable_area_m2"]
categorical = ["source", "group_id", "exclude_reason", "include", "n_rooms", "in_expA_sample"]


def same_masks(a, b):
    """Compare every raster layer, treating the service targets as an unordered set."""
    attrs = "labels origin resolution wall window entrance entrance_extension kitchen".split()
    return all(np.array_equal(getattr(a, k), getattr(b, k)) for k in attrs) and sorted(
        x.tobytes() for x in a.service_targets
    ) == sorted(x.tobytes() for x in b.service_targets)


def compare(args):
    raw, arch, ref, screen, root = args
    key = ref["unit_key"]
    unit = Unit.from_dict(json.loads(arch["unit_json"]))
    alt = Unit.from_dict(json.loads(raw))
    assert unit.unit_key == alt.unit_key == key
    assert all(arch[k] == ref[k] for k in categorical), key
    assert all(abs(arch[k] - ref[k]) <= 1e-6 for k in metrics), key
    assert unit.n_rooms == ref["n_rooms"] and unit.group_id == ref["group_id"]
    assert abs(unit.interior.area - ref["nia_m2"]) <= 1e-6
    assert abs(unit.classes["furnishable"].area - ref["furnishable_area_m2"]) <= 1e-6
    assert arch["geometry_hash"] == ref["geometry_hash"]
    hashed = bool(ref["geometry_hash"])
    if hashed:
        assert geometry_hash(unit) == ref["geometry_hash"], key
    agreement = not hashed or geometry_hash(alt) == ref["geometry_hash"]
    row = dict(
        unit_key=key,
        source=ref["source"],
        sampled=ref["in_expA_sample"],
        public_area_agrees=abs(alt.interior.area - ref["nia_m2"]) <= 1e-6,
        hash_present=hashed,
        public_hash_agrees=agreement if hashed else None,
        archive_verified=True,
    )
    if screen is not None:
        verdict, grid, _, _ = evaluate_empty(unit, masks=True)
        assert (
            verdict["reason"] == screen["reason"] and verdict["evaluable"] == screen["evaluable"]
        ), key
        assert abs(verdict["b_reachable_share"] - screen["b_reachable_share"]) < 1e-8, key
        masks = same_masks(grid, rasterize(alt, 0.1, 0.6, 0.15))
        row.update(
            matched=True,
            reason=verdict["reason"],
            raster_equal=masks,
            evaluable=verdict["evaluable"],
        )
        write_json(root / "verified" / (key.replace(":", "_") + ".json"), unit.to_dict())
    return row


def main(args, digest):
    ref = pd.read_csv("results/corpus/corpus_units.csv", low_memory=False, keep_default_na=False)
    screen = pd.read_csv("results/expA/evaluability.csv").set_index("unit_key").to_dict("index")
    with gzip.open(args.archive, "rt", encoding="utf8") as stream:
        original = [json.loads(line) for line in stream]
    source = {row["unit_key"]: row for row in original}
    assert len(source) == len(original) and set(screen).issubset(source)
    select = ref[ref.unit_key.isin(source)]
    select = select.copy()
    select[metrics] = select[metrics].astype(float)
    assert len(select) == len(source)
    assert set(ref[ref.in_expA_sample].unit_key) == set(screen)
    raw = pd.read_parquet(
        args.rebuild / "data/processed/corpus_units.parquet", columns=["unit_key", "unit_json"]
    ).set_index("unit_key")
    jobs = [
        (
            raw.at[r["unit_key"], "unit_json"],
            source[r["unit_key"]],
            r,
            screen.get(r["unit_key"]),
            args.root,
        )
        for r in select.to_dict("records")
    ]
    with ProcessPoolExecutor(max_workers=args.cores) as pool:
        result = list(tqdm(pool.map(compare, jobs, chunksize=12), total=len(jobs)))
    ledger = pd.DataFrame(result).assign(config_hash=digest)
    selected = ledger[ledger.sampled].copy()
    assert selected.matched.all() and selected.unit_key.nunique() == len(screen)
    assert selected.evaluable.sum() == 2619 and (~selected.evaluable.astype(bool)).sum() == 123
    ledger.to_csv(out / "archive_geometry.csv", index=False)
    selected[["unit_key", "source", "matched", "reason", "config_hash"]].to_csv(
        out / "rescreen_archive.csv", index=False
    )
    counts = selected.groupby("source").agg(
        n=("unit_key", "size"),
        verified=("matched", "sum"),
        masks_equal=("raster_equal", "sum"),
        included=("evaluable", "sum"),
        original_hash_reproduced=("public_hash_agrees", "sum"),
    )
    counts.assign(config_hash=digest).to_csv(out / "archive_counts.csv")
    print(counts.to_string())


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("rebuild", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("--cores", type=int, default=2)
    args = p.parse_args()
    _, digest, _ = start_run(args, "18_reconcile")
    if not args.dry_run:
        main(args, digest)
