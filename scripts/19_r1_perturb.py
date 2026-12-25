"""Repeat controlled defects on a preselected stratified sample of final layouts."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path
import gzip
import json

import pandas as pd
from tqdm import tqdm

from fea.geometry.raster import rasterize
from fea.geometry.unit import Unit
from fea.households import parse_households
from fea.io import prepare_cli, start_run
from fea.validate import validate_layout
from r1_production import old, new

OUT = Path("results/r1")
RECORDS = OUT / "sample_placements.json.gz"
FLAGS = {
    "original": None,
    "outside": "body_outside_allowed",
    "offset": "off_grid_anchor",
    "state": "invalid_state",
    "overlap": "body_overlap",
    "assignment": "invalid_assigned_instances",
}


def extract(records: Path, sample: pd.DataFrame) -> None:
    """Store only assignment inputs for public replay, excluding geometry and results."""
    layouts = {}
    for row in sample.itertuples():
        r = json.loads((records / row.layout_file).read_text(encoding="utf8"))
        assert r["validator"]["pass"]
        selected = {
            k: r[k]
            for k in ("unit_key", "household", "strategy", "resolution_m", "items", "service")
        }
        for v in selected["service"].values():
            for entries in v.values():
                for entry in entries:
                    entry.pop("model_credit", None)
        layouts[str(row.sheet)] = selected
    with gzip.GzipFile(RECORDS, "wb", mtime=0) as f:
        f.write(json.dumps(layouts, separators=(",", ":")).encode("utf8"))


def materialize(root: Path, layout: dict):
    """Restore the common input grid and schedule without generating candidates."""
    name = layout["household"]
    conf = new if name.startswith(("H3", "H4")) else old
    h = parse_households(conf["households"], conf["furniture"])[name]
    u = Unit.from_dict(
        json.loads(
            (root / "verified" / (layout["unit_key"].replace(":", "_") + ".json")).read_text(
                encoding="utf8"
            )
        )
    )
    assert u.unit_key == layout["unit_key"]
    r = conf["raster"]
    grid = rasterize(
        u,
        r["resolution_m"],
        h.overrides.get("walking_width", conf["furniture"]["meta"]["walking_width"]),
        r["source_gap_close_m"],
    )
    return grid, conf, h


def inject(layout: dict, grid, kind: str) -> dict | None:
    """Return an isolated alteration or None if the necessary object is absent."""
    m = deepcopy(layout)
    if kind == "original":
        return m
    if kind == "assignment":
        for v in m["service"].values():
            for entries in v.values():
                if entries:
                    entries[0]["by"] = ["unavailable#99999"]
                    return m
        return None
    if not m["items"]:
        return None
    a = m["items"][0]
    if kind == "outside":
        a["x"] = grid.origin[0] - 100 * grid.resolution
    elif kind == "offset":
        a["x"] += grid.resolution / 2
    elif kind == "state":
        a["states"]["normal"]["night"] = "unavailable_state"
    elif kind == "overlap":
        clone = deepcopy(a)
        clone["instance_id"] = a["type"] + "#99999"
        assert clone["instance_id"] not in {i["instance_id"] for i in m["items"]}
        m["items"].append(clone)
    else:
        raise ValueError(kind)
    return m


def check(task: tuple) -> list[dict]:
    """Require the intended rejection code. Separate ineligible and exceptional cases."""
    record, layout, root = task
    grid, config, household = materialize(root, layout)
    for k in ("unit_key", "household", "strategy"):
        assert record[k] == layout[k]
    rows = []
    for kind, flag in FLAGS.items():
        m = inject(layout, grid, kind)
        row = dict(
            sheet=record["sheet"],
            test=kind,
            expected=flag,
            eligible=m is not None,
            target_flag=None,
            rejected=None,
            detected=None,
            other_flags=None,
            error=None,
        )
        if m is not None:
            try:
                result = validate_layout(m, grid, config, household)
            except Exception as exc:
                if kind == "original":
                    raise
                row.update(error=type(exc).__name__, detected=False)
            else:
                codes = {x.split(":")[0] for x in result["violations"]}
                if kind == "original":
                    assert result["pass"] and abs(result["fci"] - record["fci_validator"]) < 1e-8
                    assert abs(result["tb"] - record["tb"]) < 1e-8
                row.update(
                    target_flag=flag in codes,
                    rejected=not result["pass"],
                    detected=flag in codes and not result["pass"],
                    other_flags=len(codes - {flag}),
                )
        rows.append(row)
    return rows


def main(a, digest: str) -> None:
    """Report original controls alongside every attempted perturbation."""
    sample = pd.read_csv(OUT / "expert_full.csv")
    assert len(sample) == sample.sheet.nunique() == 96
    assert not sample.duplicated(["pop", "band", "household", "strategy"]).any()
    if a.extract:
        extract(a.extract, sample)
    with gzip.open(RECORDS, "rt", encoding="utf8") as f:
        layouts = json.load(f)
    ref = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    sample = sample.merge(
        ref[["unit_key", "household", "strategy", "fci_validator", "tb"]],
        on=["unit_key", "household", "strategy"],
        validate="1:1",
    )
    assert len(sample) == len(layouts) == 96
    tasks = [(r, layouts[str(r["sheet"])], a.root) for r in sample.to_dict("records")]
    with ProcessPoolExecutor(max_workers=a.cores) as pool:
        df = pd.DataFrame(
            [row for group in tqdm(pool.map(check, tasks), total=len(tasks)) for row in group]
        )
    assert len(df) == len(FLAGS) * 96
    summary = df.groupby("test").agg(
        total=("sheet", "size"),
        eligible=("eligible", "sum"),
        errors=("error", "count"),
        target_flag=("target_flag", "sum"),
        rejected=("rejected", "sum"),
        detected=("detected", "sum"),
        additional=("other_flags", lambda x: (x > 0).sum()),
    )
    df.assign(config_hash=digest).to_csv(OUT / "sample_mutations.csv", index=False)
    summary.assign(config_hash=digest).to_csv(OUT / "sample_mutations_summary.csv")
    print(summary.to_string())


if __name__ == "__main__":
    parser = prepare_cli(__doc__)
    parser.add_argument("root", type=Path, help="Verified geometry directory")
    parser.add_argument(
        "--extract", type=Path, help="Read original layouts for the initial assignment export"
    )
    parser.add_argument("--cores", type=int, default=2)
    a = parser.parse_args()
    _, digest, _ = start_run(a, "19_perturb")
    if not a.dry_run:
        main(a, digest)
