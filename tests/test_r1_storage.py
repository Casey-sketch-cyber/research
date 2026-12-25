"""Exact service fractions for the two quarter-unit storage perturbations."""

import json
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from importlib import import_module
from pathlib import Path
import sys

from ortools.sat.python import cp_model
import pandas as pd
import pytest
from shapely.geometry import LineString

from fea.furniture.library import library
from fea.solve.cpsat import Model, storage_scale
from fea.validate import validate_layout
from test_candidates import empty_room

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from r1_production import new, old, schedule, prepare, verify_storage_scale


@pytest.mark.parametrize("config", [old, new], ids=["A", "F1"])
@pytest.mark.parametrize("label,units", [("storage0.5", 0.75), ("storage1.5", 2.25)])
def test_quarter_storage_score_agrees_with_exact_credit_and_validator(config, label, units):
    cfg = deepcopy(config)
    h = schedule(cfg, "H4_parent_child", label)
    room = empty_room()
    door = LineString([(0, 0), (1, 0)])
    room = replace(room, doors=[door], entrance=door, walls=room.walls.difference(door))
    kit = cfg["furniture"]
    kit["static_items"] = {"shelving": kit["static_items"]["shelving"]}
    kit["transformable_items"] = {}
    kit["max_instances"]["shelving"] = 1
    grid, cand = prepare(room, cfg, h)
    model = Model(grid, h, library(kit, "S0"), cand, "S0", cfg)
    assert model.storage_scale == 20
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    assert solver.solve(model.model) == cp_model.OPTIMAL
    expected = 2.0 / 28 * (0.5 / units)
    assert solver.value(model.primary) / float(model.primary_scale) == pytest.approx(expected)
    layout = model.extract(solver, room, "S0", "test")
    check = validate_layout(layout, grid, cfg, h)
    assert check["pass"], check["violations"]
    assert check["fci"] == pytest.approx(expected)


@pytest.mark.parametrize("cfg", [old, new], ids=["A", "F1"])
def test_only_two_affected_conditions_in_entire_assignment(cfg):
    jobs = pd.read_csv("results/r1/allocation.csv", low_memory=False).fillna({"label": "base"})
    subjects = jobs.groupby(["household", "label"]).size()
    assert len(subjects) == 29
    scales = Counter()
    for (h, label), count in subjects.items():
        k = storage_scale(schedule(cfg, h, label), library(cfg["furniture"]))
        assert (k == 20) == (h == "H4_parent_child" and label in ("storage0.5", "storage1.5"))
        scales[k] += count
    assert scales == {10: 7240, 20: 200}


def test_resume_and_reduction_reject_tenth_rounded_quarter_jobs(tmp_path):
    run = import_module("18_r1_run").run
    job = dict(id=0, kind="C", unit_key="dummy", household="H4_parent_child", label="storage0.5")
    (tmp_path / "cache").mkdir()
    path = tmp_path / "cache/0.json"
    for stale in [{}, {"storage_scale": 10}, {"storage_scale": 20.1}]:
        path.write_text(json.dumps({"job": job, "rows": [stale]}))
        with pytest.raises(ValueError, match="storage scale"):
            run((tmp_path, job))
    verify_storage_scale(job, [{"storage_scale": 20}])
    verify_storage_scale(dict(job, label="evening0"), [{}])
    verify_storage_scale(dict(job, household="H1_single_commuter"), [{}])
    with pytest.raises(ValueError, match="storage scale"):
        verify_storage_scale(job, [{"storage_scale": 20}, {}])

def test_audit_includes_both_superseded_conditions_and_excludes_spurious_scores():
    check = import_module("18_r1_inference").check_storage_audit
    jobs = pd.read_csv("results/r1/allocation.csv", low_memory=False)
    data = jobs[jobs.household.eq("H4_parent_child") & jobs.label.isin(["storage0.5", "storage1.5"])]
    ledger = data.rename(columns={"label": "scenario"}).reset_index(drop=True)
    repeats = pd.concat([ledger.assign(storage_scale=20)] * 6)
    ledger["original_scale"], ledger["corrected_scale"] = 10, 20
    ledger["initial_disposition"] = "superseded_complete"
    columns = ["initial_model_score", "initial_validator_score"]
    ledger[columns] = float("nan")
    ledger.loc[0, "initial_disposition"] = "score_mismatch"
    ledger.loc[0, columns] = [0.1, 0.2]
    check(repeats, ledger)
    for bad in [ledger.iloc[1:], ledger.assign(original_scale=20)]:
        with pytest.raises(AssertionError):
            check(repeats, bad)
    with pytest.raises(AssertionError):
        check(repeats, ledger.assign(initial_model_score=0.1))
    ledger.loc[0, columns] = [0.2, 0.2]
    with pytest.raises(AssertionError):
        check(repeats, ledger)

def test_storage_mismatch_direction_and_magnitude_follow_the_fractional_requirement():
    diagnose = import_module("18_r1_inference").storage_discrepancies
    ledger = pd.DataFrame(
        dict(
            scenario=["storage0.5", "storage1.5", "storage1.5"],
            initial_disposition=["score_mismatch", "score_mismatch", "superseded_complete"],
            initial_model_score=[(0.5 / 0.8) / 14, (1.0 / 2.2) / 14, None],
            initial_validator_score=[(0.5 / 0.75) / 14, (1.0 / 2.25) / 14, None],
        )
    )
    small, large = diagnose(ledger)
    assert small["min_difference"] < 0 < large["max_difference"]
    assert small["compatible"] == large["compatible"] == 1
    assert large["first_attempts"] == 2 and large["other_superseded"] == 1
    ledger.loc[1, "initial_model_score"] = 0.7
    with pytest.raises(ValueError, match="Unexplained"):
        diagnose(ledger)
