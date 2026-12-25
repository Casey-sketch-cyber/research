"""Checks for matched search diagnostics, including the separate limited-pool repeat."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
matched = import_module("23_r1_matched")
pool = import_module("24_r1_concurrency")
ROOT = Path("results/r1")


def test_matched_contrasts_precede_standardization():
    f = pd.DataFrame(
        dict(
            unit_key=["w", "z"] * 3,
            strategy=["S0", "S0", "S1", "S1", "S2", "S2"],
            score=[0, 0.5, 0.25, 0.5, 0.75, 0.5],
        )
    )
    a = matched.measures(f)
    cells = pd.Series({"z": "b", "w": "a", "x": "b", "y": "b"})
    result = matched.describe(a["time"], a["form"], cells)
    assert result["standardized"] == pytest.approx(0.125)
    assert result["mean"] == pytest.approx(0.25)
    assert result["mean_difference"] == pytest.approx(0.125)
    assert result["exact"] == result["higher"] == result["positive"] == 1
    assert result["lower"] == 0
    with pytest.raises(AssertionError):
        matched.describe(a["time"], a["form"], pd.concat([cells, pd.Series({"v": "c"})]))
    with pytest.raises(AssertionError):
        matched.measures(f.iloc[:-1])
    f.loc[4, "score"] = 0.1
    with pytest.raises(AssertionError):
        matched.measures(f)


def test_retained_scores_do_not_imply_search_success():
    f = pd.DataFrame(
        dict(
            status=["TIMEOUT_WITH_INCUMBENT", "OPTIMAL", "FEASIBLE", "TIMEOUT_WITH_INCUMBENT"],
            termination=[None, None, "primary_bound_incumbent", None],
            reach_iterations=[3, 1, 0, 4],
            objective=[np.nan, 99.0, np.nan, 40.0],
            shared_from_strategy=["S2", None, None, None],
            time_s=[30, 5, 0.9, 30],
        )
    )
    assert matched.attribution(f) == dict(
        n=4,
        timeout_incumbent=2,
        primary_exit=1,
        zero_iterations=1,
        with_objective=2,
        no_objective_timeout=1,
        shared=1,
        optimal=1,
        median_seconds=17.5,
    )


def test_unchanged_historical_assignment():
    f = pd.read_csv(ROOT / "allocation.csv", low_memory=False)
    jobs = pool.subset(f.to_dict("records"))
    assert len(jobs) == 960 and len({j["unit_key"] for j in jobs}) == 240
    with pytest.raises(AssertionError):
        pool.subset(jobs[:-1] + jobs[:1])
    with pytest.raises(AssertionError):
        pool.subset([dict(jobs[0], mult=2), *jobs[1:]])


def test_solve_setting_mismatch_and_missing_units_are_rejected():
    d = pd.read_csv(ROOT / "trials2.csv.gz", low_memory=False)
    v = d[(d.kind == "H") & (d.seed == pool.seed) & (d.mult == 1)].copy().reset_index(drop=True)
    pool.validate(v, v)
    for name, value in [
        ("cap", 5),
        ("seed", 999),
        ("validated", False),
        ("score", 1.1),
        ("reach_iterations", 31),
    ]:
        modified = v.copy()
        modified.loc[0, name] = value
        with pytest.raises(AssertionError):
            pool.validate(modified, v)
    with pytest.raises(AssertionError):
        pool.validate(v.iloc[:-1], v)


def test_published_comparisons_and_signs():
    v = pd.read_csv(ROOT / "display/matched_scores.csv")
    typed = v[v.final]
    assert (typed.exact + typed.lower + typed.higher == typed.n).all()
    archive = typed[typed.run == "archived"]
    assert len(archive) == 48 and (archive.exact == archive.n).all()
    assert np.allclose(archive.mean_difference, 0)
    v = typed[typed.metric.isin(["total", "time", "form"])]
    z = v.pivot(index=["pop", "h", "run", "mult", "seed"], columns="metric", values="standardized")
    assert np.allclose(z["total"], z["time"] + z["form"])
    status = pd.read_csv(ROOT / "display/matched_status.csv")
    grouped = status.groupby(["pop", "h", "run", "mult", "seed", "stage", "strategy"]).n.sum()
    assert set(grouped.unique()) == {40, 200}
    if (ROOT / "pool_trials.csv.gz").is_file():
        assert (len(typed), len(status)) == (336, 504)
        assert len(v[(v.run == "limited") & (v["pop"] == "observed")]) == 12
