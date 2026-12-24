"""Create blinded plan sheets and a blank form for a possible independent assessment.

No ratings are inferred. The layout assignment sample is fixed separately
from the presentation order. Release only the assessor folder to a rater.
"""

from __future__ import annotations

from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import gzip
import json
import math

import numpy as np
import pandas as pd
from shapely import from_wkt
from shapely.ops import unary_union

from fea.geometry.unit import Unit
from fea.validate import _rectangles, validate_layout

TRIAL = import_module("19_r1_perturb")
ROOT = Path("results/r1")
SEED = 20261224
FILL = "#E7F0F4"
GRAY = "#C4CDD2"
DARK = "#142F44"
SOFT = "#466277"
BLUE = "#006998"
GREEN = "#006B58"
GOLD = "#BC7212"
RED = "#A82D40"
WALL = "#21313D"
FONT = "StudySans"
BOLD = "StudySansBold"
HEADINGS = {
    "H1": "One adult who commutes",
    "H2": "One adult who works at home",
    "H3": "Two adults, one working at home",
    "H4": "One parent and one child",
}
LABELS = {
    "single_bed": "Single bed",
    "double_bed": "Double bed",
    "wardrobe": "Wardrobe",
    "shelving": "Shelving",
    "desk": "Desk",
    "dining_table_2": "Dining table for two",
    "dining_table_4": "Dining table for four",
    "sofa_2": "Sofa for two",
    "armchair": "Armchair",
    "wall_bed_single": "Single wall bed",
    "wall_bed_double": "Double wall bed",
    "wall_bed_over_sofa": "Wall bed over sofa",
    "sofa_bed": "Sofa bed",
    "drop_leaf_table": "Drop-leaf table",
    "fold_down_desk": "Fold-down desk",
    "extendable_table": "Extendable table",
}
TOKENS = {
    "sleep_1": "Sleep for one",
    "sleep_2": "Sleep for two",
    "lounge_1": "Seat one",
    "lounge_2": "Seat two",
    "dine_2": "Dine together for two",
    "dine_4": "Dine together for four",
    "work_1": "Work surface for one",
}
RATING = ["schedule_fit", "access_to_services", "access_to_items", "operating_space"]
FIELDS = ["case", *RATING, "critical_slot", "notes"]


def plan_order(seed=SEED):
    sample = pd.read_csv(ROOT / "expert_full.csv")
    assert sample.groupby(["pop", "band", "household", "strategy"]).size().eq(1).all()
    assert len(sample) == 96 and sample.sheet.is_unique
    # Shuffle presentation only. Keep all 96 cases and all day variants.
    rng = np.random.default_rng(seed)
    order = sample.iloc[rng.permutation(len(sample))].reset_index(drop=True)
    order["case"] = [f"L{i+1:03d}" for i in range(len(order))]
    return order


def text(canvas, x, y, s, size=11, bold=False, color=DARK, align="left", limit=None):
    """Use a top-down reference on a landscape sheet."""
    font = BOLD if bold else FONT
    if limit is not None and canvas.stringWidth(s, font, size) > limit:
        raise ValueError("Text exceeds its assigned column: " + s)
    canvas.setFillColor(color)
    canvas.setFont(font, size)
    height = canvas._pagesize[1]
    draw = {
        "left": canvas.drawString,
        "right": canvas.drawRightString,
        "center": canvas.drawCentredString,
    }
    draw[align](x, height - y - size * 0.34, s)


def box(c, x, y, w, h, color):
    c.setFillColor(color)
    c.rect(x, c._pagesize[1] - y - h, w, h, stroke=0, fill=1)


def rule(c, x, y, x2, y2, color="#B2C2CE", lw=0.8):
    height = c._pagesize[1]
    c.setLineWidth(lw)
    c.setStrokeColor(color)
    c.line(x, height - y, x2, height - y2)


def geo(c, shape, xy, color, stroke=None, width=0.7):
    if shape is None or shape.is_empty:
        return
    if hasattr(shape, "geoms"):
        for part in shape.geoms:
            geo(c, part, xy, color, stroke, width)
        return
    area = shape.geom_type == "Polygon"
    if not area and shape.geom_type not in ("LineString", "LinearRing"):
        return
    path = c.beginPath()
    for g in ([shape.exterior, *shape.interiors] if area else [shape]):
        points = [xy(x, y) for x, y, *_ in g.coords]
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        if area:
            path.close()
    c.setFillColor(color)
    c.setStrokeColor(stroke or color)
    c.setLineWidth(width)
    c.drawPath(path, stroke=int(bool(stroke) or not area), fill=int(area), fillMode=0)


def items_for(layout, conf, hh):
    f = conf["furniture"]
    raw = {**f["static_items"], **f["transformable_items"]}
    factor = hh.overrides.get(
        "global_clearance_scale", f["meta"]["global_clearance_scale"]
    )
    out = []
    for i, item in enumerate(layout["items"], 1):
        spec = raw[item["type"]]
        out.append((str(i), LABELS[item["type"]], spec, item, factor))
    return out


def room(c, unit, layout, items, variant, slot, pos, geom):
    center_x, center_y, w, h = pos
    origin_x, origin_y, sc = geom
    floor = c._pagesize[1] - center_y

    def xy(x, y):
        return center_x + (x - origin_x) * sc, floor + (y - origin_y) * sc

    for key, color in [
        ("furnishable", "#F2F5F3"),
        ("walkable_only", "#F5F5F5"),
        ("storage_only", "#F4EADB"),
        ("fixed_service", GRAY),
    ]:
        geo(c, unit.classes[key], xy, color)
    for k in ["kitchen_region_geometry"]:
        if k in unit.meta:
            geo(c, from_wkt(unit.meta[k]), xy, GRAY)
    geo(c, unit.walls, xy, WALL, stroke=WALL, width=1.2)
    for layer, color in [
        (unit.windows, BLUE),
        (unit.doors, GOLD),
        ([unit.entrance], RED),
    ]:
        for geometry in layer:
            geo(
                c,
                geometry,
                xy,
                color,
                stroke=color,
                width=2.65 if color == RED else 1.85,
            )
    res = layout["resolution_m"]
    marks = []
    for code, _, spec, it, factor in items:
        state = it["states"][variant][slot]
        (dx, dy, bx, by), _, _ = _rectangles(
            spec, state, res, it["orientation_deg"], factor
        )
        tx, ty = xy(it["x"] + dx * res, it["y"] + dy * res)
        a, b = bx * res * sc, by * res * sc
        assert tx > center_x - w / 2 - 1 and tx + a < center_x + w / 2 + 1
        assert ty > floor - h / 2 - 1 and ty + b < floor + h / 2 + 1
        c.setFillColor("#D3E6E4")
        c.setStrokeColor(GREEN)
        c.setLineWidth(0.92)
        c.rect(tx, ty, a, b, fill=1, stroke=1)
        if state == "stowed":
            c.saveState()
            clip = c.beginPath()
            clip.rect(tx, ty, a, b)
            c.clipPath(clip, stroke=0, fill=0)
            c.setStrokeColor(GREEN)
            c.setLineWidth(0.88)
            for q in np.arange(-b, a, 5.4):
                c.line(tx + q, ty, tx + q + b, ty + b)
            c.restoreState()
        marks.append((code, tx + a / 2, ty + b / 2))
    for k, (code, x, y) in enumerate(marks):
        mind = min(
            (math.hypot(x - a, y - b) for z, (idx, a, b) in enumerate(marks) if z != k),
            default=50,
        )
        size = min(10.8, mind * 0.78)
        if size < 7.5:
            raise ValueError(f"Two item labels lack room: {code}, {size}")
        c.setFillColor("#FFFFFF")
        c.circle(x, y, size * 0.61, fill=1, stroke=0)
        text(c, x, c._pagesize[1] - y, code, size, True, DARK, "center")
    return len(marks)


def needs(v, s):
    demand = v.demand[s.name]
    if len(demand) == 2 and all(d.need == "sleep_1" for d in demand):
        return "Two separate sleeping places"
    if not demand:
        return "No furniture task specified"
    parts = []
    for d in demand:
        t = TOKENS[d.need] if d.need != "storage" else f"Storage × {d.units:g}"
        parts.append(t if d.weight == 1 else t + " (optional)")
    return " + ".join(parts)


def draw(c, key, layout, unit, hh, conf, v, index):
    width, height = c._pagesize
    margin = 28
    cw = (width - 2 * margin - 24) / 3
    box(c, margin, 20, 64, 34, DARK)
    text(c, margin + 32, 37, key, 16, True, "white", "center")
    text(c, 105, 37, HEADINGS[hh.name[:2]], 16.5, True)
    day = "Usual day" if v.name == "normal" else "Day with dinner guests"
    if len(hh.variants) > 1:
        day += (
            f"    {v.frequency:.1%} of days     ·     {index+1} of {len(hh.variants)}"
        )
    text(c, width - margin, 37, day, 13.3, True, BLUE, "right")
    items = items_for(layout, conf, hh)
    bounds = unary_union(
        [unit.interior, unit.walls, *unit.windows, *unit.doors, unit.entrance]
    ).bounds
    x1, y1, x2, y2 = bounds
    sc = min((cw - 34) / (x2 - x1), 200 / (y2 - y1))
    geom = ((x2 + x1) / 2, (y2 + y1) / 2, sc)
    # Do not show routes, assignment flags or fitted scores to an assessor.
    counts = []
    for k, s in enumerate(hh.slots):
        left = margin + (cw + 12) * (k % 3)
        top = 69 + (k // 3) * 260
        box(c, left, top, cw, 41, FILL)
        clock = f"{int(s.start):02d}:00–{int(s.end):02d}:00"
        text(c, left + 10, top + 12, f"{k+1}   {s.name.capitalize()}", 11.4, True)
        text(c, left + cw - 10, top + 12, clock, 10.6, False, SOFT, "right")
        text(c, left + 10, top + 29, needs(v, s), 10.8, False, DARK, limit=cw - 20)
        counts.append(
            room(
                c,
                unit,
                layout,
                items,
                v.name,
                s.name,
                (left + cw / 2, top + 149, cw, 211),
                geom,
            )
        )
    assert len(counts) == 6 and set(counts) == {len(items)}
    rule(c, margin, 591, width - margin, 591)
    text(c, margin, 608, "Furniture key", 12.75, True)
    for j, (code, title, spec, it, _) in enumerate(items):
        left = margin + 226 * (j % 5)
        top = 630 + 47 * (j // 5)
        text(c, left, top, code, 11.5, True, GREEN)
        text(c, left + 20, top, title, 10.9, True, limit=199)
        if "storage_units" in spec:
            detail = f"Storage capacity {spec['storage_units']:g}"
        elif it["type"] == "wall_bed_over_sofa" or it["type"] == "sofa_bed":
            detail = "Compact state seats two"
        elif it["type"] == "extendable_table":
            detail = "Compact for two, open for four"
        elif "states" in spec:
            detail = "Only usable when open"
        else:
            detail = "Fixed state"
        text(c, left + 20, top + 14, detail, 9.75, False, SOFT, limit=199)
        if "states" in spec:
            compact = [
                str(z + 1)
                for z, s in enumerate(hh.slots)
                if it["states"][v.name][s.name] == "stowed"
            ]
            note = (
                "Open in all slots"
                if not compact
                else (
                    "Compact in all slots"
                    if len(compact) == 6
                    else "Compact in slots " + ", ".join(compact)
                )
            )
            text(c, left + 20, top + 27, note, 9.4, False, GREEN, limit=199)
    rule(c, margin, 723, width - margin, 723)
    for i, (color, name) in enumerate(
        [
            (RED, "Entry"),
            (GOLD, "Other door"),
            (BLUE, "Window"),
            (GRAY, "Fixed service"),
            ("#D3E6E4", "Furniture"),
            ("#F4EADB", "Storage only"),
        ]
    ):
        xx = margin + i * 137
        box(c, xx, 744, 16, 8, color)
        text(c, xx + 24, 748, name, 10.35, False)
    left = width - margin - sc - 7
    rule(c, left, 748, left + sc, 748, DARK, 2)
    for b in [left, left + sc]:
        rule(c, b, 745, b, 751, DARK, 1.15)
    text(c, left - 9, 748, "1 m", 10.5, True, DARK, "right")
    text(
        c,
        margin,
        777,
        "Hatching indicates a compact state. Read furniture numbers across all six plans. Use the scale bar on this sheet only.",
        11.05,
    )
    text(
        c,
        margin,
        803,
        "Rate one case after reviewing all its day types. Record any inaccessible item, blocked route or unmet activity by time slot.",
        10.9,
        False,
        SOFT,
    )
    text(
        c,
        width - margin,
        803,
        f"Sheet {c.getPageNumber():03d}",
        10.75,
        True,
        SOFT,
        "right",
    )
    c.showPage()


def booklet(root, out):
    from matplotlib import get_data_path
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.pagesizes import landscape, A3
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    for tag, f in [(FONT, "DejaVuSans.ttf"), (BOLD, "DejaVuSans-Bold.ttf")]:
        pdfmetrics.registerFont(
            TTFont(tag, str(Path(get_data_path()) / "fonts/ttf" / f))
        )
    pub, priv = out / "assessor", out / "coordinator"
    for path in [pub, priv]:
        path.mkdir(exist_ok=True, parents=True)
    sample = plan_order()
    with gzip.open(TRIAL.RECORDS, "rt", encoding="utf-8") as f:
        layouts = json.load(f)
    sol = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    book = Canvas(
        str(pub / "Layout_sheets.pdf"),
        pagesize=landscape(A3),
        invariant=1,
        pageCompression=1,
    )
    book.setTitle("Layout assessment sheets")
    book.setAuthor("Study team")
    book.setSubject("Furniture schedules")
    key = []
    for record in sample.itertuples():
        l = layouts[str(record.sheet)]
        assert all(
            l[k] == getattr(record, k) for k in ["unit_key", "household", "strategy"]
        )
        grid, conf, h = TRIAL.materialize(root, l)
        unit = Unit.from_dict(
            json.loads(
                (
                    root / "verified" / (record.unit_key.replace(":", "_") + ".json")
                ).read_text(encoding="utf8")
            )
        )
        valid = validate_layout(l, grid, conf, h)
        match = sol[
            (sol.unit_key == record.unit_key)
            & (sol.household == h.name)
            & (sol.strategy == record.strategy)
        ]
        assert (
            len(match) == 1
            and valid["pass"]
            and np.isclose(match.iloc[0].fci_validator, valid["fci"])
        )
        assert np.isclose(match.iloc[0].tb, valid["tb"])
        pg = book.getPageNumber()
        book.bookmarkPage(record.case)
        book.addOutlineEntry(record.case, record.case, level=0, closed=False)
        for i, v in enumerate(h.variants):
            draw(book, record.case, l, unit, h, conf, v, i)
        key.append(
            dict(
                case=record.case,
                sheet=record.sheet,
                first_page=pg,
                last_page=book.getPageNumber() - 1,
                unit_key=record.unit_key,
                source=unit.source,
                household=h.name,
                strategy=record.strategy,
                area_band=record.band,
                fci=valid["fci"],
                tb=valid["tb"],
            )
        )
    assert book.getPageNumber() == 121
    book.save()
    pd.DataFrame(key).to_csv(priv / "Linkage_key.csv", index=False)
    pd.DataFrame({"case": sample.case}).reindex(columns=FIELDS).to_csv(
        pub / "Ratings_blank.csv", index=False
    )
    print(
        f"{len(key)} cases from {sample.unit_key.nunique()} dwellings, 120 sheets, {120*6} plans."
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, help="Parent of the validated geometry directory")
    p.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Private folder for forms and linkage key",
    )
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        booklet(args.root, args.out)
