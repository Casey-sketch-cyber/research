"""Geometry controls in dimensions that do not follow the solver grid."""

from pathlib import Path
import ast
import runpy
import sys

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "scripts/25_r1_vector.py"
sys.path.insert(0, str(SOURCE.parent))
try:
    api = runpy.run_path(str(SOURCE))
finally:
    sys.path.pop(0)
Placement = api["Placement"]


def test_disjoint_from_grid_and_solver_modules():
    names = []
    for node in ast.walk(ast.parse(SOURCE.read_text(encoding="utf8"))):
        if isinstance(node, ast.Import):
            names.extend(n.name for n in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.append(node.module)
    assert not any(n.startswith(("fea", "r1_production", "phase")) for n in names)


@pytest.mark.parametrize(
    "angle,body,front,left",
    [
        (0, (100, 200, 850, 650), (100, 650, 850, 1200), (0, 200, 100, 650)),
        (90, (-350, 200, 100, 950), (-900, 200, -350, 950), (-350, 100, 100, 200)),
        (180, (-650, -250, 100, 200), (-650, -800, 100, -250), (100, -250, 200, 200)),
        (270, (100, -550, 550, 200), (550, -550, 1100, 200), (100, 200, 550, 300)),
    ],
)
def test_anchor_rotation_and_nominal_dimensions(angle, body, front, left):
    item = dict(x=0.1, y=0.2, orientation_deg=angle, type="small")
    style = dict(footprint=[0.75, 0.45], clearance=dict(front=0.55, left=0.1))
    spec = dict(states={"open": style}, serves={"open": ["work"]})
    got = api["place"](item, "open", {"small": spec})
    assert got == Placement(body, (front, left), False)


def test_touching_and_one_millimetre_intrusions():
    p = Placement((0, 0, 330, 500), ((0, 500, 330, 777),), False)
    edge = Placement((330, 0, 660, 500), ((0, 500, 330, 777),), False)
    body = Placement((329, 0, 660, 500), (), False)
    clearance = Placement((20, 776, 300, 850), (), False)
    count = api["contacts"]
    assert count([p, edge]) == dict(
        bodies=2, body_pairs=1, strip_body_pairs=2, body_hits=0, strip_hits=0
    )
    assert count([p, body])["body_hits"] == 1
    assert count([p, clearance])["strip_hits"] == 1
    assert count([p, clearance])["body_hits"] == 0
    assert count([])["bodies"] == count([p])["body_pairs"] == 0
    with pytest.raises(ValueError):
        api["mm"](0.1234)


def test_vector_boundary_storage_and_partitions():
    shape = {
        "classes": {
            "furnishable": "POLYGON ((0 0, 1 0, 1 2, 0 2, 0 0))",
            "storage_only": "POLYGON ((1 0, 2 0, 2 2, 1 2, 1 0))",
        },
        "walls": (
            "GEOMETRYCOLLECTION (LINESTRING (0.5 0, 0.5 2),"
            " POLYGON ((0 1, 0.2 1, 0.2 2, 0 2, 0 1)))"
        ),
    }
    measure = api["source_checks"](shape)
    assert measure(Placement((0, 0, 500, 500), (), False)) == (0, 0)
    assert measure(Placement((0, 0, 501, 500), (), False)) == (0, 1)
    assert measure(Placement((500, 0, 1250, 500), (), False)) == (0.125, 0)
    assert measure(Placement((500, 0, 1250, 500), (), True)) == (0, 0)
    assert measure(Placement((0, 1000, 200, 2000), (), False)) == (0.2, 0)


def test_offline_replay_counts_every_slot(monkeypatch, tmp_path):
    import shutil

    origin = SOURCE.parents[1] / "results" / "r1"
    for key in ["sample_placements.json.gz", "vector_zones.csv", "expert_full.csv"]:
        shutil.copyfile(origin / key, tmp_path / key)
    mod = api["run"].__globals__
    monkeypatch.setitem(mod, "R", tmp_path)
    monkeypatch.setitem(mod, "ZONES", tmp_path / "vector_zones.csv")
    monkeypatch.setitem(mod, "A", origin.parent / "expA_f1")
    api["run"](None)
    table = api["table"]
    for filename in ("vector_slots.csv", "vector_summary.csv"):
        assert table(origin / filename) == table(tmp_path / filename)
    all_rows = table(tmp_path / "vector_slots.csv")
    assert len({(v["sheet"], v["variant"], v["slot"]) for v in all_rows}) == 720
    assert sum(int(v["bodies"]) for v in all_rows) == 4152
    totals = table(tmp_path / "vector_summary.csv")[-1]
    assert int(totals["states_with_positive_overhang"]) == 5
    assert 0 < float(totals["max_outside_m2"]) < api["AREA_TOL"]
    assert int(totals["flagged_slots"]) == 0
