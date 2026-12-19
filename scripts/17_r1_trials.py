"""C, E and H. Run from repository root with src on PYTHONPATH."""

import argparse, json, hashlib, os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import pandas as pd
from tqdm import tqdm
from fea.config import load_config
from fea.geometry.unit import Unit
from fea.geometry.raster import rasterize
from fea.households import parse_households
from fea.solve.cpsat import solve_layout
from fea.validate import validate_layout
from shapely import from_wkt, affinity


def _resize(d, k):
    def scale(x):
        return affinity.scale(from_wkt(x), k, k, origin=(0, 0)).wkt if x else x

    return dict(
        d,
        classes={a: scale(b) for a, b in d["classes"].items()},
        walls=scale(d["walls"]),
        entrance=scale(d["entrance"]),
        doors=list(map(scale, d["doors"])),
        windows=list(map(scale, d["windows"])),
        meta={
            a: scale(b) if a.endswith("_geometry") and isinstance(b, str) else b
            for a, b in d["meta"].items()
        },
    )


def _variants(h):
    for mode, values in dict(
        night=[0.75, 1.25],
        work=[0, 0.3, 0.6, 1],
        guest=[0, 0.143, 0.286],
        storage=[0.5, 1.5],
        evening=[0],
    ).items():
        for x in values:
            slots = h.slots
            if mode == "night":
                slots = tuple(
                    replace(
                        s,
                        start=0,
                        end=s.hours
                        * (x if s.name == "night" else 1)
                        * 24
                        / (16 + 8 * x),
                    )
                    for s in slots
                )

            def change(d):
                if mode == "work" and d.weight == 0.3:
                    return replace(d, weight=x)
                if mode == "storage" and d.need == "storage":
                    return replace(d, units=d.units * x)
                return d

            variants = tuple(
                replace(
                    v,
                    frequency=(
                        (x if v.name == "guests" else 1 - x)
                        if mode == "guest" and len(h.variants) > 1
                        else v.frequency
                    ),
                    demand={
                        s: (
                            tuple(change(d) for d in ds)
                            if mode != "evening" or s != "evening"
                            else ()
                        )
                        for s, ds in v.demand.items()
                    },
                )
                for v in h.variants
            )
            yield mode + str(x), replace(h, slots=slots, variants=variants)


def _run(args):
    d, name, seed, cap, area, extra, path, digest = args
    cache = Path("logs/r1") / (hashlib.sha256(str(args).encode()).hexdigest() + ".json")
    if cache.exists():
        return json.loads(cache.read_text())
    c = load_config(path)
    base = c["seed"]
    h = parse_households(c["households"], c["furniture"])[name]
    c["seed"] = seed
    c["raster"]["anchor_stride_m"] = 0.1 if area + extra <= 20 else 0.2
    c["solver"]["time_limit_s"] = cap
    unit = Unit.from_dict(_resize(d, ((area + extra) / area) ** 0.5) if extra else d)
    grid = rasterize(unit)
    prev = None
    rows = []
    for s in (["S0"] if extra else ["S0", "S1", "S2"]):
        prev = solve_layout(unit, h, s, c, prev)
        check = validate_layout(prev, grid, c, h)
        info = prev["solver"]
        row = dict(
            unit_key=d["unit_key"],
            household=name,
            strategy=s,
            seed=seed,
            cap=cap,
            extra=extra,
            valid=check["pass"],
            score=check["fci"] if check["pass"] else None,
            config_hash=digest,
            **{
                k: info.get(k)
                for k in [
                    "status",
                    "objective",
                    "bound",
                    "termination",
                    "primary_upper_bound",
                ]
            },
        )
        if not extra and seed == base and cap == 15 and check["pass"]:
            for label, h2 in _variants(h):
                layout = prev
                if label == "evening0":
                    layout = dict(
                        prev,
                        service={
                            v: {**a, "evening": []} for v, a in prev["service"].items()
                        },
                    )
                alt = validate_layout(layout, grid, c, h2)
                assert alt["pass"], alt["violations"]
                row[label] = alt["fci"]
        rows.append(row)
        if not check["pass"]:
            break
    tmp = cache.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, default=float))
    tmp.replace(cache)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config/project.yaml")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    c = load_config(a.config)
    seed = c["seed"]
    digest = hashlib.sha256((str(c) + Path(__file__).read_text()).encode()).hexdigest()
    units = {}
    for f in ["results/pilot/pilot_units.json", "results/corpus/sample_units.json"]:
        for d in json.load(open(f))["units"]:
            units[d["unit_key"]] = d
    for f in Path("results/layouts").rglob("*_unit.json"):
        d = json.loads(f.read_text(encoding="utf8"))
        units[d["unit_key"]] = d
    x = pd.read_csv("results/expA_f1/analysis_p1/paired_equivalent_area.csv")
    x = x[
        x.unit_key.isin(units)
        & x.pooling.isin(["real_plans", "D3"])
        & (x.reference_pooling == x.pooling)
        & (x.method == "median_bin_cummax")
    ].copy()
    x["band"] = pd.cut(x.nia_m2.round(6), [8, 20, 30, 40, 51], right=False)
    sample = (
        x.drop_duplicates("unit_key")
        .groupby(["source", "band"], observed=True)
        .sample(1, random_state=seed)
    )
    tasks = [
        (units[r.unit_key], h, z, t, r.nia_m2, 0, a.config, digest)
        for r in sample.itertuples()
        for h in x.household.unique()
        for z in [seed, seed + 1]
        for t in [5, 15]
    ]
    for h, g in x[
        x.identified_positive_area_gain
        & x.household.str.startswith(("H3", "H4"))
        & (x.source != "D3")
    ].groupby("household"):
        tasks.extend(
            (units[r.unit_key], h, seed, 15, r.nia_m2, e, a.config, digest)
            for r in g.sample(min(8, len(g)), random_state=seed).itertuples()
            for e in range(2, 21, 2)
        )
    print(sample[["source", "band"]], len(tasks), flush=True)
    if not a.dry_run:
        Path("logs/r1").mkdir(parents=True, exist_ok=True)
        Path("results/r1").mkdir(exist_ok=True)
        with ProcessPoolExecutor(
            max_workers=min(16, max(1, 32 // c["solver"]["num_workers"]))
        ) as pool:
            z = pd.DataFrame(
                [
                    r
                    for rows in tqdm(pool.map(_run, tasks), total=len(tasks))
                    for r in rows
                ]
            )
        z["gap"] = (z.bound - z.objective).abs() / z.objective.abs().clip(lower=1)
        z.to_csv("results/r1/trials.csv", index=False)
        z.groupby(["strategy", "cap"]).score.describe().to_csv("logs/r1/trials.log")
