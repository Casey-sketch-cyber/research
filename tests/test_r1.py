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
