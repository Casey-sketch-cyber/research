"""Re-solve HK models and export additive validated slot contributions."""

from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
import pandas as pd
from tqdm import tqdm
from fea.geometry.unit import Unit
from fea.households import demanded_hours
from fea.io import prepare_cli, start_run, write_json
from fea.config import config_hash
from phase11_kit_design import kit_configuration
from phase11_kit_solver import solve_quality, objective_score
from phase11_kit_validator import quality_metrics
from r1_production import solve, prepare

kits = json.loads(Path("results/expK/candidate_kits.json").read_text())
dims = [
    "wall_bed_width_single",
    "wall_bed_width_double",
    "desk_width",
    "desk_depth_deployed",
    "table_width",
    "table_depth_deployed",
]
types = [
    "wall_bed_single",
    "wall_bed_double",
    "fold_down_desk",
    "fold_down_desk",
    "drop_leaf_table",
    "drop_leaf_table",
]


def losses(c):
    variables = c["experiments"]["K_kit_design"]["variables"]
    items = c["furniture"]["transformable_items"]
    values = []
    for i, (key, kind) in enumerate(zip(dims, types)):
        curve = variables[key]
        size = items[kind]["states"]["deployed"]["footprint"][int(i in (3, 5))]
        values.append(1 - float(np.interp(size, curve["values"], curve["q"])))
    return values, {t: 1 - max(v for v, k in zip(values, types) if k == t) for t in set(types)}


def components(layout, c, h, grid, s):
    loss, q = losses(c)
    v = quality_metrics(layout, grid, c, h, q)
    assert v["pass"]
    item = {x["instance_id"]: x["type"] for x in layout["items"]}
    rows = []
    for day in h.variants:
        for slot in h.slots:
            by = {
                r["demand_id"]: r["by"] for r in layout["service"].get(day.name, {}).get(slot.name, [])
            }
            for d in day.demand[slot.name]:
                used = {
                    item[i]
                    for i in by.get(d.id, [])
                    if f"{day.name}:{slot.name}:{i}" not in v["unreachable_items"]
                }
                factors = [a if t in used and d.need != "storage" else 0 for a, t in zip(loss, types)]
                contribution = (
                    day.frequency
                    * slot.hours
                    * d.weight
                    * v["credits"].get(d.id, 0)
                    / demanded_hours(h, day.name)
                )
                rows.append(
                    dict(
                        unit_key=layout["unit_key"],
                        household=h.name,
                        strategy=s,
                        variant=day.name,
                        slot=slot.name,
                        demand=d.id,
                        credit=contribution,
                        **dict(zip(dims, factors)),
                        config_hash=config_hash(c),
                    )
                )
    assert abs(sum(x["credit"] * (1 - max(x[k] for k in dims)) for x in rows) - v["fciq"]) < 1e-8
    return rows


def job(args):
    key, name, kit, tag = args
    path = Path("logs/hk2") / (key.replace(":", "_") + "_" + name + ".json")
    if path.exists():
        return
    u = Unit.from_dict(json.loads((Path("hk") / (key.replace(":", "_") + ".json")).read_text()))
    layouts, _, c, h, g, cand = solve(u, name)
    rows = []
    for s, l in layouts.items():
        rows.extend(components(l, c, h, g, s))
    if kit:
        _, q = losses(c)
        choices = []
        for l in layouts.values():
            other = deepcopy(l)
            other["strategy"] = "S2"
            v = quality_metrics(other, g, c, h, q)
            assert v["pass"]
            choices.append((objective_score(v), other))
        score, warm = max(reversed(choices), key=lambda x: x[0])
        if score[0] < 1 - 1e-8 or score[1] < -1e-9:
            warm = solve_quality(u, h, "S2", c, q, (g, cand), warm)
        rows.extend(components(warm, c, h, g, "S2_kit"))
        k, _ = kit_configuration(c, name, next(x for x in kits[name] if x["kit_id"] == kit))
        _, q = losses(k)
        g, cand = prepare(u, k, h)
        l = solve_quality(u, h, "S2", k, q, (g, cand))
        rows.extend(components(l, k, h, g, tag))
    write_json(path, rows)


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("--cores", type=int, default=32)
    a = p.parse_args()
    start_run(a, "18_hk")
    cat = pd.read_csv("results/g3_review/hong_kong/cases.csv")
    alt = pd.read_csv("results/g3_review_k3/hk_kit_cases.csv")
    lookup = {(r.unit_key, r.household): (r.kit_id, r.strategy) for r in alt.itertuples()}
    jobs = [
        (k, h, *lookup.get((k, h), (None, None)))
        for k, h in cat.groupby(["unit_key", "household"]).groups
    ]
    if not a.dry_run:
        with ProcessPoolExecutor(max_workers=max(1, min(96, a.cores) // 4)) as pool:
            list(tqdm(pool.map(job, jobs), total=len(jobs)))
