"""Audit scheduled rectangles without a grid, solver or validator import.

Rebuild the room comparisons from the separate normalized source polygons with
--geometry DIR. The portable --summaries-only mode repeats all rectangle tests
and reads the saved per-body measurements for the room comparisons.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import gzip
from itertools import combinations
import json
from pathlib import Path
import re

from tqdm import tqdm

from r1_release_run import options

R = Path("results/r1")
A = Path("results/expA_f1")
ZONES = R / "vector_zones.csv"
AREA_TOL = 1e-8  # m² per body
EDGE_TOL = 1e-8  # m, for linear partitions
Rect = tuple[int, int, int, int]


@dataclass(frozen=True)
class Placement:
    body: Rect
    clear: tuple[Rect, ...]
    storage_only: bool


def mm(distance: float) -> int:
    """Check millimetre precision. Do not round to a layout cell."""
    x = float(distance) * 1000
    if abs(x - round(x)) > 1e-5:
        raise ValueError("Not an integral millimetre dimension or coordinate")
    return round(x)


def place(item: dict, state: str, catalogue: dict) -> Placement:
    """Place the local right and front axes in room coordinates."""
    spec = catalogue[item["type"]]
    rules = spec.get("states", {"static": spec})[state]
    x, y = mm(item["x"]), mm(item["y"])
    ux, uy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[
        item["orientation_deg"]
    ]

    def room(a, b, c, d) -> Rect:
        p, q = x + a * ux - b * uy, y + a * uy + b * ux
        r, s = x + c * ux - d * uy, y + c * uy + d * ux
        return min(p, r), min(q, s), max(p, r), max(q, s)

    width, depth = map(mm, rules["footprint"])
    strips = []
    for side, length in rules.get("clearance", {}).items():
        gap = mm(length)
        if gap:
            strips.append(
                room(
                    *{
                        "front": (0, depth, width, depth + gap),
                        "back": (0, -gap, width, 0),
                        "left": (-gap, 0, 0, depth),
                        "right": (width, 0, width + gap, depth),
                    }[side]
                )
            )
    roles = spec["serves"]
    tokens = roles if isinstance(roles, list) else sum(roles.values(), [])
    return Placement(
        room(0, 0, width, depth), tuple(strips), set(tokens) == {"storage"}
    )


def overlaps(a: Rect, b: Rect) -> bool:
    """Contact along an edge or at a corner has zero area."""
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def contacts(placed: list[Placement]) -> dict:
    """Count unordered body pairs and directed strip-to-other-body comparisons."""
    body_hits = strip_hits = 0
    for u, v in combinations(placed, 2):
        body_hits += overlaps(u.body, v.body)
        strip_hits += sum(overlaps(r, v.body) for r in u.clear)
        strip_hits += sum(overlaps(r, u.body) for r in v.clear)
    n = len(placed)
    return dict(
        bodies=n,
        body_pairs=n * (n - 1) // 2,
        strip_body_pairs=sum(len(p.clear) for p in placed) * max(0, n - 1),
        body_hits=body_hits,
        strip_hits=strip_hits,
    )


def source_checks(unit: dict):
    """Use the vector class polygons and actual walls before any gap filling."""
    from shapely import GeometryCollection, box, from_wkt

    def lines(g):
        if g.geom_type in ("LineString", "LinearRing"):
            yield g
        for part in getattr(g, "geoms", ()):
            yield from lines(part)

    labels = {k: from_wkt(v) for k, v in unit["classes"].items()}
    walls = from_wkt(unit["walls"])
    partitions = list(lines(walls))
    allowed = labels.get("furnishable", GeometryCollection())
    storage = allowed.union(labels.get("storage_only", GeometryCollection()))
    zones = {False: allowed.difference(walls), True: storage.difference(walls)}

    def measure(p: Placement) -> tuple[float, int]:
        body = box(*(v / 1000 for v in p.body))
        outside = body.difference(zones[p.storage_only]).area
        if not partitions:
            return outside, 0
        inner = body.buffer(-EDGE_TOL, join_style="mitre")
        return outside, int(any(line.intersects(inner) for line in partitions))

    return measure


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as data:
        return list(csv.DictReader(data))


def save(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        output = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        output.writeheader()
        output.writerows(rows)


def summary(records, rooms, pop):
    selected = [r for r in records if pop == "all" or r["pop"] == pop]
    cases = {r["sheet"] for r in selected}
    measurements = [m for m in rooms if m["sheet"] in cases]
    hits = [r for r in selected if r["flagged"]]
    fields = (
        "bodies",
        "body_pairs",
        "strip_body_pairs",
        "body_hits",
        "strip_hits",
        "outside_bodies",
        "partition_hits",
    )
    return dict(
        pop=pop,
        layouts=len(cases),
        slots=len(selected),
        layout_item_states=len(measurements),
        states_with_positive_overhang=sum(m["outside_m2"] > 0 for m in measurements),
        empty_slots=sum(r["bodies"] == 0 for r in selected),
        **{key: sum(r[key] for r in selected) for key in fields},
        flagged_slots=len(hits),
        flagged_layouts=len({r["sheet"] for r in hits}),
        max_outside_m2=max(r["max_outside_m2"] for r in selected),
        config_hash=selected[0]["config_hash"],
    )


def run(geometry: Path | None, verify=False):
    specs = {}
    for tag in ("original_", ""):
        cfg = json.loads(
            (A / (tag + "config_snapshot.json")).read_text(encoding="utf8")
        )
        furniture = cfg["furniture"]
        assert furniture["meta"]["global_clearance_scale"] == 1
        specs[tag] = (
            furniture["static_items"] | furniture["transformable_items"],
            cfg["households"],
        )
    with gzip.open(R / "sample_placements.json.gz", "rt", encoding="utf8") as f:
        layouts = json.load(f)
    draw = table(R / "expert_full.csv")
    assert len(draw) == len(layouts) == 96
    assert {r["sheet"] for r in draw} == set(layouts)
    assert len({r["config_hash"] for r in draw}) == 1
    strata = Counter((r["pop"], r["band"], r["household"], r["strategy"]) for r in draw)
    assert len(strata) == 96
    saved = {}
    if geometry is None or verify:
        released = table(ZONES)
        saved = {(z["sheet"], z["item"], z["state"]): z for z in released}
        assert len(released) == len(saved)
    rooms, slots = [], []
    for case in tqdm(draw, desc="Nominal rectangles"):
        sheet, unit = case["sheet"], case["unit_key"]
        layout = layouts[sheet]
        name = layout["household"]
        assert re.fullmatch(r"D[123]:[a-f0-9]{20}", unit)
        assert unit == layout["unit_key"] and name == case["household"]
        assert case["strategy"] == layout["strategy"]
        catalogue, schedule = specs["original_" if name[:2] in ("H1", "H2") else ""]
        params = schedule["households"][name]
        assert not params.get("overrides")
        items = layout["items"]
        assert len({item["instance_id"] for item in items}) == len(items)
        if geometry is not None:
            path = geometry / (unit.replace(":", "_") + ".json")
            shape = json.loads(path.read_text(encoding="utf8"))
            assert shape["unit_key"] == unit
            measure = source_checks(shape)
        cache = {}
        for variant in params["variants"]:
            for slot in schedule["slots"]:
                placed, areas, barriers = [], [], 0
                for item in items:
                    state = item["states"][variant][slot]
                    key = sheet, item["instance_id"], state
                    if key not in cache:
                        p = place(item, state, catalogue)
                        if geometry is not None:
                            area, barrier = measure(p)
                        if geometry is None or verify:
                            row = saved.pop(key)
                            assert row["config_hash"] == case["config_hash"]
                            a, b = float(row["outside_m2"]), int(row["partition"])
                            assert 0 <= a < float("inf") and b in (0, 1)
                            if verify:
                                assert abs(area - a) <= AREA_TOL and barrier == b
                                assert (area > AREA_TOL) == (a > AREA_TOL)
                            else:
                                area, barrier = a, b
                        cache[key] = p, area, barrier
                        rooms.append(
                            dict(
                                sheet=sheet,
                                item=key[1],
                                state=state,
                                outside_m2=area,
                                partition=barrier,
                                config_hash=case["config_hash"],
                            )
                        )
                    p, area, barrier = cache[key]
                    placed.append(p)
                    areas.append(area)
                    barriers += barrier
                counts = contacts(placed)
                flags = sum(a > AREA_TOL for a in areas)
                failed = bool(
                    counts["body_hits"] or counts["strip_hits"] or flags or barriers
                )
                slots.append(
                    dict(
                        sheet=sheet,
                        pop=case["pop"],
                        variant=variant,
                        slot=slot,
                        **counts,
                        max_outside_m2=max(areas, default=0.0),
                        outside_bodies=flags,
                        partition_hits=barriers,
                        flagged=int(failed),
                        config_hash=case["config_hash"],
                    )
                )
    assert not saved and len(slots) == 720
    totals = [summary(slots, rooms, pop) for pop in ("observed", "generated", "all")]
    if not verify:
        if geometry is not None:
            save(ZONES, rooms)
        save(R / "vector_slots.csv", slots)
        save(R / "vector_summary.csv", totals)
    print("Unique layout–item–state checks", len(rooms))
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--geometry", type=Path, help="Directory of verified unit JSON files"
    )
    mode.add_argument(
        "--summaries-only", action="store_true", help="Read saved room measurements"
    )
    parser.add_argument(
        "--verify", action="store_true", help="Compare polygons without writing outputs"
    )
    parser.add_argument("--dry-run", action="store_true")
    args = options(parser, "vectors")
    if args.verify and not args.geometry:
        parser.error("--verify needs --geometry")
    if not args.dry_run:
        run(args.geometry, args.verify)
