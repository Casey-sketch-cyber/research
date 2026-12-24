"""Independent numerical guardrails for the external dimensional comparison."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
criterion = import_module("19_r1_criterion")


def test_room_thresholds_and_compactness():
    f = criterion.bedspaces
    assert f(2.61, 3.11, 0.4) == 2
    assert f(2.61, 3.11, 0.399) == 0
    assert f(2.6, 3.1, 0.7) == 1
    assert f(2.41, 3.21, 0.9) == 2
    assert f(2.21, 3.61, 0.9) == 2
    assert f(1.9, 1.9, 0.9) == 0
    assert f(1.61, 2.51, 0.9) == 1
    assert f(1.91, 1.91, 0.9) == 1


def test_area_standardization_restricts_to_shared_support():
    a = pd.DataFrame({"two": [0, 1, 1, 0, 1, 0], "band": [10, 10, 10, 12, 12, 14]})
    for k in criterion.OUTCOMES:
        a[k] = [0.5, 0.75, 0.75, 0.6, 0.7, 1]
    r = criterion.compare(a, "test", True, np.random.default_rng(0), 50)
    assert len(r) == 4
    assert r[0]["compared"] == 5 and r[0]["groups"] == 2
    expected = 0.25 * 3 / 5 + 0.1 * 2 / 5
    for v in r:
        assert v["difference"] == pytest.approx(expected)
        assert v["lo"] == pytest.approx(expected) and v["hi"] == pytest.approx(expected)
    bad = criterion.compare(a.assign(two=1), "test", True, np.random.default_rng(0), 50)
    assert all(not v["supported"] and np.isnan(v["difference"]) for v in bad)


def test_complete_room_cohort_and_mutation_controls():
    d = Path("results/r1")
    b = pd.read_csv(d / "bedroom_cohort.csv")
    assert len(b) == b.unit_key.nunique() == 873
    assert (b.dimension_only >= b.places).all()
    assert b.n_rooms.sum() == len(pd.read_csv(d / "bedroom_dimensions.csv"))
    assert b.S0_sleep.equals(b[["normal", "guests"]].min(axis=1))
    p = pd.read_csv(d / "bedroom_convergence.csv")
    actual = p.query('rule=="window" and adjusted==False and outcome=="S0"').iloc[0]
    assert actual.difference == pytest.approx(
        b[b.places >= 2].S0.mean() - b[b.places < 2].S0.mean()
    )
    m = pd.read_csv(d / "sample_mutations.csv")
    assert not m.duplicated(["sheet", "test"]).any() and len(m) == 96 * 6
    assert not m.loc[m.test == "original", "rejected"].any()
    assert (m.detected == (m.target_flag & m.rejected)).all()
    assert m.error.isna().all()
    assert m.loc[m.eligible & (m.test != "original"), "detected"].all()
