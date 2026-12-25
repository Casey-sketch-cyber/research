"""Published 2 by 2 correction and revision guardrails."""

from pathlib import Path
import ast
import runpy
import numpy as np
import pytest

stats = runpy.run_path(str(Path(__file__).parents[1] / "scripts/17_r1_stats.py"))


def test_separation():
    # 2 by 2 equivalence in Puhr et al., doi:10.1002/sim.7273.
    x = np.repeat([0, 1], [10, 10])
    y = np.r_[np.ones(4), np.zeros(6), np.ones(10)]
    _, b = stats["firth"](x, y)
    assert np.exp(b) == pytest.approx((10.5 * 6.5) / (0.5 * 4.5))


def test_curve_left_boundary_and_ties():
    a = np.array([[9, 0.2, 0.5], [11, 0.5, 0.8], [13, 0.8, 0.8]])
    pos, all_gains = stats["curve"](a)
    np.testing.assert_allclose(pos, [2])
    np.testing.assert_allclose(all_gains, [2, 2, 0])


def test_no_solver_constraint_imports():
    tree = ast.parse(
        (Path(__file__).parents[1] / "src/fea/validate.py").read_text(encoding="utf8")
    )
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for name in [getattr(node, "module", "") or ""] + [
                v.name for v in node.names
            ]:
                assert not {"solve", "cpsat", "candidates"} & set(name.split("."))


def test_first_point_of_isotonic_plateau_under_roundoff():
    x = np.array([19.0, 25.0, 31.0, 33.0, 39.0])
    v = np.array([0.4, 0.65, 0.9615384615384613, 0.9615384615384613, 1.0])
    test = np.array([0.1, 0.4, 0.525, 0.9615384615384615, 0.98, 1.0, 1.1])
    found = stats["isotonic_inverse"](x, v, test)
    np.testing.assert_allclose(found, [19, 19, 22, 31, 35.88, 39, 39])
    beyond = stats["isotonic_inverse"](x, v, np.array([v[2] + 1e-9]))
    assert 33 < beyond[0] < 33.001


@pytest.mark.parametrize("method", ["pava", "smooth"])
def test_roundoff_cannot_select_a_left_boundary_case(method):
    # Three flat runs retain both boundary levels after smoothing.
    static = np.repeat([0.2, 0.5, 0.8], 3)
    switched = static.copy()
    static[1] = np.nextafter(0.2, 1)
    switched[1] = switched[4] = np.nextafter(0.8, 1)
    a = np.column_stack((np.arange(9, 27, 2), static, switched))
    pos, all_gains = stats["curve"](a, method=method)
    assert len(pos) == 1 and pos[0] == all_gains[4] > 0
    assert all_gains[1] > pos[0]
