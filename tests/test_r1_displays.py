"""Guard the displayed comparison sets and the prospective assessment workflow."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
ratings = import_module("19_r1_rating_report")
assess = import_module("19_r1_assessment")
R = Path("results/r1/display")


def test_benchmark_deficit_denominators():
    x = pd.read_csv(R / "benchmark_pairs.csv")
    y = pd.read_csv(R / "benchmark_summary.csv").set_index("method").loc["production"]
    best = x[["production", "cp_sat", "greedy_footprint", "simulated_annealing"]].max(
        axis=1
    )
    missed = best - x.production
    assert len(x) == 200 and (missed > 1e-9).sum() == 11
    assert missed.mean() == pytest.approx(y.mean_deficit_all)
    assert missed[missed > 1e-9].mean() == pytest.approx(y.mean_deficit_if_below)
    assert y.mean_deficit_all == pytest.approx(11 * y.mean_deficit_if_below / 200)


def test_matched_firth_support_and_zero_scores():
    x = pd.read_csv(R / "sensitivity_arms.csv")
    assert x.groupby("condition_id").n.sum().tolist() == [200] * 15
    assert x.change_delta_supported.sum() == 45
    assert (x.change_delta_status == "reported").sum() == 26
    flags = x[
        ["S0_supported", "S2_supported", "matched_S0_supported", "matched_S2_supported"]
    ]
    assert x.change_delta_supported.equals(flags.all(axis=1))
    assert x.change_delta_point.notna().equals(x.change_delta_supported)
    assert x.change_delta_hi.notna().equals(
        x.change_delta_supported & (x.change_delta_valid >= 800)
    )
    assert (x.loc[x.label == "Grid 0.20 m", "n_structural_zero"] == 3).all()
    assert x.loc[x.ablation == "walking_width", "n_structural_zero"].sum() == 87
    row = x.loc[x[x.ablation == "time_limit_s"].change_mean_fci_S2.abs().idxmax()]
    assert row.value == "60" and row.household.startswith("H4")


def test_blinded_allocation_and_form(tmp_path):
    key = assess.plan_order()
    assert key["case"].nunique() == len(key) == 96 and key.unit_key.nunique() == 91
    assert key.sheet.tolist() == assess.plan_order().sheet.tolist()
    assert set(key.sheet) == set(assess.plan_order(seed=0).sheet)
    assert not set(assess.FIELDS).intersection(
        ["sheet", "source", "strategy", "unit_key", "fci", "tb"]
    )
    assert list(ratings.FIELDS) == assess.RATING
    file = tmp_path / "blank.csv"
    key[["case"]].reindex(columns=assess.FIELDS).to_csv(file, index=False)
    with pytest.raises(ValueError, match="Blank"):
        ratings.load_form(file, key)


def test_rank_ties_resampling_and_agreement():
    a = np.array([1.0, 1.0, 2.0, 4.0, 4.0, 5.0])
    b = np.array([2.0, 3.0, 3.0, 4.0, 5.0, 5.0])
    assert ratings.kappa(a, a) == pytest.approx((6, 1))
    assert ratings.kappa(a, b)[1] == pytest.approx(ratings.kappa(b, a)[1])
    assert np.isnan(ratings.kappa(np.ones(6), np.ones(6))[1])
    assert np.isnan(ratings.rho(a, np.zeros(6)))
    assert ratings.rho(a, 6 - a) == pytest.approx(-1)
    sample = pd.DataFrame(
        {
            "fci": a / 5,
            "mean_schedule_fit": a,
            "unit_key": list("aabcde"),
            "source": "X",
        }
    )
    q = ratings.association(sample, 100)
    assert q["dwellings"] == 5 and q["cases"] == 6
    assert q["lower"] == pytest.approx(1)
    assert q["upper"] == pytest.approx(1)
    assert q == ratings.association(sample, 100)
