"""Rebuild both generated design grids, check overlap and export each shape once."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

from fea.io import prepare_cli, start_run, write_json
from fea.data.d3_shells import load_d3
from fea.geometry.normalize import normalize
from phase07_evaluability import evaluate_empty

raster_digest = import_module("18_r1_inputs").raster_digest
OUT = Path("results/r1")


def build_area(item):
    """Generate the complete template set at one size and screen each empty layout."""
    config, area, destination = item
    c = deepcopy(config)
    c["shells_D3"]["areas_m2"] = [area]
    rows = []
    for unit in load_d3(c):
        u = normalize(unit)
        p = u.meta["parameters"]
        shape = "|".join(
            str(p[k]) for k in ("aspect_ratio", "entrance_position", "window_position")
        )
        status, grid, *_ = evaluate_empty(u, masks=True)
        if not status["evaluable"]:
            raise ValueError(f"Generated unit failed the empty screen: {u.unit_key}")
        rows.append(
            {
                "unit_key": u.unit_key,
                "area_m2": area,
                "nia_m2": u.interior.area,
                "shape": shape,
                "group_id": u.group_id,
                "evaluable": status["evaluable"],
                "raster_sha256": raster_digest(grid),
            }
        )
        if destination:
            write_json(destination / (u.unit_key.replace(":", "_") + ".json"), u.to_dict())
    assert len(rows) == 30 and len({r["shape"] for r in rows}) == 30
    return rows


def check_membership(x, main, hk, masks):
    """Require exact identifiers, schedule-independent raster masks and grid attributes."""
    for table in (x, main, hk, masks):
        assert table.unit_key.is_unique
    assert set(x.unit_key) == set(main.unit_key) | set(hk.unit_key)
    assert set(masks.unit_key) == set(main.unit_key)
    f = x.set_index("unit_key")
    for old in [main, hk]:
        z = f.loc[old.unit_key]
        np.testing.assert_allclose(z.nia_m2, old.nia_m2, atol=1e-6, rtol=0)
    q = f.loc[hk.unit_key]
    for field in ["area_m2", "shape", "evaluable"]:
        assert np.array_equal(q[field].to_numpy(), hk[field].to_numpy())
    assert np.array_equal(f.loc[main.unit_key].group_id.to_numpy(), main.group_id.to_numpy())
    assert np.array_equal(
        f.loc[masks.unit_key].raster_sha256.to_numpy(), masks.raster_sha256.to_numpy()
    )
    y = x.copy()
    y["primary_D3"] = y.unit_key.isin(main.unit_key)
    y["hk_grid"] = y.unit_key.isin(hk.unit_key)
    y["shared"] = y.primary_D3 & y.hk_grid
    assert set(y.loc[y.shared, "unit_key"]) == set(
        hk.loc[hk.origin.eq("accepted_D3"), "unit_key"]
    )
    assert set(y.loc[~y.primary_D3, "unit_key"]) == set(
        hk.loc[hk.origin.eq("integer_size_completion"), "unit_key"]
    )
    y = y.sort_values(["area_m2", "shape"]).reset_index(drop=True)
    return y


def run(config, digest, cores, output, geometry):
    """Compare all generated cases with the two published input rosters."""
    if cores < 1:
        raise ValueError("At least one CPU is required")
    sizes = sorted(set(config["shells_D3"]["areas_m2"]) | set(range(8, 21)))
    jobs = [(config, size, geometry) for size in sizes]
    if geometry:
        geometry.mkdir(parents=True, exist_ok=False)
    if cores == 1:
        records = list(tqdm(map(build_area, jobs), total=len(jobs)))
    else:
        with ProcessPoolExecutor(max_workers=min(cores, len(jobs))) as executor:
            records = list(tqdm(executor.map(build_area, jobs), total=len(jobs)))
    x = pd.DataFrame([d for block in records for d in block])
    main = pd.read_csv("results/corpus/expA_sample.csv").query("source == 'D3'")
    hk = pd.read_csv("results/scenario_hk/frozen_shells.csv")
    masks = pd.read_csv(OUT / "raster_checks.csv").query("source == 'D3'")
    y = check_membership(x, main, hk, masks)
    assert (len(y), y.primary_D3.sum(), y.hk_grid.sum(), y.shared.sum()) == (570, 510, 390, 330)
    assert set(y.loc[~y.primary_D3, "area_m2"]) == {17, 19}
    assert not y.duplicated(["area_m2", "shape"]).any() and y["shape"].nunique() == 30
    assert y.evaluable.all()
    summary = (
        y.groupby("area_m2")
        .agg(
            unique_units=("unit_key", "size"),
            primary_D3=("primary_D3", "sum"),
            hk_grid=("hk_grid", "sum"),
            shared=("shared", "sum"),
        )
        .reset_index()
    )
    assert len(summary) == 19 and summary.unique_units.eq(30).all()
    output.mkdir(parents=True, exist_ok=True)
    for stem, frame in [("generated_grids", y), ("grid_overlap", summary)]:
        frame.assign(config_hash=digest).to_csv(output / (stem + ".csv"), index=False)
    print(
        "Unique generated geometries",
        len(y),
        "main",
        y.primary_D3.sum(),
        "scenario",
        y.hk_grid.sum(),
        "common",
        y.shared.sum(),
    )


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument(
        "--geometry", type=Path, help="New folder for one normalized JSON per geometry"
    )
    p.add_argument("--cores", type=int, default=4)
    args = p.parse_args()
    config, digest, _ = start_run(args, "20_geometry")
    if not args.dry_run:
        run(config, digest, args.cores, args.out, args.geometry)
