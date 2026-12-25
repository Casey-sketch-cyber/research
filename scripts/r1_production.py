"""Reconstruct A and corrected F1 with production candidates and sharing."""

import json
from copy import deepcopy
from dataclasses import replace
from importlib import import_module
from pathlib import Path
from fea.config import config_hash
from fea.households import parse_households
from fea.furniture.candidates import generate_candidates
from fea.furniture.library import library
from fea.geometry.raster import rasterize
from fea.solve.cpsat import solve_layout, storage_scale
from fea.validate import validate_layout

share = import_module("06_revision").share
trial = import_module("17_r1_trials")
base = Path("results/expA_f1")
old, new, run = [
    json.loads((base / f).read_text())
    for f in ("original_config_snapshot.json", "config_snapshot.json", "run.json")
]
seed = new["seed"]
arms = run["production_settings"]


def verify_storage_scale(job, rows):
    """Do not admit old tenth-rounded trials for either fractional C2 condition."""
    fractional = (
        job["kind"] == "C"
        and job["household"].startswith("H4")
        and job.get("label") in ("storage0.5", "storage1.5")
    )
    expected = 20 if fractional else 10
    if not rows or any(row.get("storage_scale", 10) != expected for row in rows):
        raise ValueError(
            f"Incompatible storage scale in job {job['id']}. Preserve this cache separately "
            "and run the entire job again in a clean output directory."
        )


def settings(area):
    return arms["small" if area <= 20 + 1e-8 else "large"]


def prepare(u, c, h):
    r = c["raster"]
    grid = rasterize(
        u,
        r["resolution_m"],
        h.overrides.get("walking_width", c["furniture"]["meta"]["walking_width"]),
        r["source_gap_close_m"],
    )
    items = library(
        c["furniture"],
        clearance_scale=h.overrides.get(
            "global_clearance_scale", c["furniture"]["meta"]["global_clearance_scale"]
        ),
    )
    return grid, generate_candidates(grid, items, r["orientations_deg"], r["anchor_stride_m"])


def schedule(c, name, label):
    h = parse_households(c["households"], c["furniture"])[name]
    if label == "base":
        return h
    if label.startswith("night"):
        return replace(
            h,
            slots=tuple(
                replace(s, start=0, end=s.hours * float(label[5:])) if s.name == "night" else s
                for s in h.slots
            ),
        )
    return dict(trial._variants(h))[label]


def solve(u, name, z=seed, mult=1, label="base", static=False):
    """Return final shared triplet, independent diagnostics and prepared grid."""
    a = settings(u.interior.area)
    previous = {}
    logs = []
    for stage in (["A", "F1"] if name.startswith(("H3", "H4")) else ["A"]):
        c = deepcopy(old if stage == "A" else new)
        c["seed"] = z
        c["solver"].update(time_limit_s=a["time_limit_s"] * mult, num_workers=a["num_workers"])
        c["raster"]["anchor_stride_m"] = a["anchor_stride_m"]
        h = schedule(c, name, label)
        grid, cand = prepare(u, c, h)
        storage_ticks = storage_scale(h, library(c["furniture"]))
        layouts = {}
        prior = None
        for s in (["S0"] if static else ["S0", "S1", "S2"]):
            incumbent = deepcopy(previous.get(s))
            if incumbent:
                check = validate_layout(incumbent, grid, c, h)
                assert check["pass"] and abs(check["fci"] - incumbent["fci"]) < 1e-8
            if prior and (
                not incumbent or (prior["fci"], -prior["tb"]) > (incumbent["fci"], -incumbent["tb"])
            ):
                incumbent = deepcopy(prior)
            if incumbent:
                incumbent.update(strategy=s, config_hash=config_hash(c))
                assert validate_layout(incumbent, grid, c, h)["pass"]
            prior = solve_layout(u, h, s, c, incumbent, (grid, cand))
            check = validate_layout(prior, grid, c, h)
            assert check["pass"] and abs(check["fci"] - prior["fci"]) < 1e-8
            layouts[s] = prior
        previous = layouts if static else share(layouts, grid, c, h)
        for s, l in previous.items():
            v = validate_layout(l, grid, c, h)
            assert v["pass"] and abs(v["fci"] - l["fci"]) < 1e-8
            if label.startswith("night"):
                normalized = dict(trial._variants(schedule(c, name, "base")))[label]
                check = validate_layout(l, grid, c, normalized)
                assert check["pass"] and abs(check["fci"] - v["fci"]) < 1e-8
            info = l["solver"]
            obj, bound = info.get("objective"), info.get("bound")
            logs.append(
                dict(
                    unit_key=u.unit_key,
                    household=name,
                    strategy=s,
                    stage=stage,
                    seed=z,
                    mult=mult,
                    scenario=label,
                    storage_scale=storage_ticks,
                    cap=c["solver"]["time_limit_s"],
                    workers=a["num_workers"],
                    score=v["fci"],
                    tb=v["tb"],
                    at_bound=abs(v["fci"] - info.get("primary_upper_bound", -1)) < 1e-8
                    and v["tb"] == 0,
                    validated=v["pass"],
                    gap=None if obj is None or bound is None else abs(bound - obj) / max(1, abs(obj)),
                    config_hash=config_hash(c),
                    **{
                        k: info.get(k)
                        for k in "status objective bound termination primary_upper_bound time_s reach_iterations shared_from_strategy".split()
                    },
                )
            )
    return previous, logs, c, h, grid, cand
