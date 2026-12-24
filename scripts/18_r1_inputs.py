"""Verify public production inputs without requiring the original geometry archive.

The reference ledger contains only opaque study keys and digests, no coordinates.
Public verification accepts only units with matching metadata, masks and screens,
even when the historical polygon serialization differs.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
import pandas as pd
from tqdm import tqdm

from fea.geometry.unit import Unit
from fea.corpus import geometry_hash
from fea.io import prepare_cli, start_run, write_json
from phase07_evaluability import evaluate_empty

out = Path("results/r1")


def raster_digest(grid) -> str:
    """Bind origin, shape, pixel size, all obstacle layers and service targets."""

    def encode(arr):
        if arr is None:
            return b"null"
        a = np.asarray(arr, dtype="<i4", order="C")
        return np.asarray([a.ndim, *a.shape], dtype="<u4").tobytes() + a.tobytes()

    h = sha256(b"fea raster v1")
    h.update(np.asarray([*grid.origin, grid.resolution], dtype="<f8").tobytes())
    for k in ("labels", "wall", "window", "entrance", "entrance_extension", "kitchen"):
        h.update(k.encode("ascii"))
        h.update(encode(getattr(grid, k)))
    for target in sorted(map(encode, grid.service_targets)):
        h.update(b"target")
        h.update(target)
    return h.hexdigest()


def inspect(job) -> dict:
    """Repeat the screen, reject label changes and compute the solver-input digest."""
    row, payload, reference = job
    unit = Unit.from_dict(json.loads(payload))
    key = unit.unit_key
    assert key == row["unit_key"] and unit.source == row["source"]
    assert unit.group_id == row["group_id"] and unit.n_rooms == row["n_rooms"], key
    assert abs(unit.interior.area - row["nia_m2"]) < 1e-6, key
    assert abs(unit.classes["furnishable"].area - row["furnishable_area_m2"]) < 1e-6, key
    screen, grid, *_ = evaluate_empty(unit, masks=True)
    assert screen["evaluable"] == row["evaluable"] and screen["reason"] == row["reason"], key
    assert abs(screen["b_reachable_share"] - row["b_reachable_share"]) < 1e-8, key
    digest = raster_digest(grid)
    polygon_match = geometry_hash(unit) == row["geometry_hash"]
    if not reference:
        assert polygon_match, key
    else:
        assert digest == reference[key], key
    return dict(
        unit_key=key,
        source=unit.source,
        reason=screen["reason"],
        matched=True,
        polygon_match=polygon_match,
        raster_sha256=digest,
    )


def main(args, digest: str) -> None:
    """Read archived units only for ledger creation, otherwise use rebuilt parquet."""
    root = args.root
    sample = pd.read_csv("results/corpus/expA_sample.csv")
    e = pd.read_csv("results/expA/evaluability.csv")
    sample = sample.merge(
        e[["unit_key", "reason", "evaluable", "b_reachable_share"]], on="unit_key", validate="1:1"
    )
    assert len(sample) == len(e) == 2742
    sample = sample.sort_values("unit_key")
    keys = sample.unit_key.tolist()
    ledger = out / "raster_checks.csv"

    def target(key):
        return root / "verified" / (key.replace(":", "_") + ".json")

    if args.record:
        reference = {}
        values = {k: target(k).read_text(encoding="utf8") for k in keys}
    else:
        frozen = pd.read_csv(ledger)
        assert frozen.unit_key.tolist() == keys and frozen.config_hash.eq(digest).all()
        table = pd.read_parquet(
            root / "data/processed/corpus_units.parquet", columns=["unit_key", "unit_json"]
        )
        values = table.set_index("unit_key", verify_integrity=True).loc[keys, "unit_json"].to_dict()
        reference = frozen.set_index("unit_key").raster_sha256.to_dict()
    tasks = [
        (
            row,
            values[row["unit_key"]],
            {row["unit_key"]: reference[row["unit_key"]]} if reference else {},
        )
        for row in sample.to_dict("records")
    ]
    with ProcessPoolExecutor(max_workers=args.cores) as pool:
        rows = list(tqdm(pool.map(inspect, tasks, chunksize=12), total=len(tasks)))
    frame = pd.DataFrame(rows).assign(config_hash=digest)
    if args.record:
        frame.to_csv(ledger, index=False)
    else:
        # This diagnostic flag never converts a polygon discrepancy into an exact match.
        assert frame.raster_sha256.equals(frozen.raster_sha256)
        for k in keys:
            write_json(target(k), Unit.from_dict(json.loads(values[k])).to_dict())
        frame.to_csv(root / "verified_public.csv", index=False)
    print(
        frame.groupby("source")
        .agg(units=("matched", "size"), masks=("matched", "sum"), polygons=("polygon_match", "sum"))
        .to_string()
    )


if __name__ == "__main__":
    parser = prepare_cli(__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--record", action="store_true", help="Create reference from verified archived units"
    )
    parser.add_argument("--cores", type=int, default=2)
    args = parser.parse_args()
    _, digest, _ = start_run(args, "18_inputs")
    if not args.dry_run:
        main(args, digest)
