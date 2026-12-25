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
            reach_iterations=[3, 1, 0, 30],
            cap=[30, 30, 30, 120],
            objective=[np.nan, 99.0, np.nan, 40.0],
            shared_from_strategy=["S2", None, None, None],
            time_s=[30, 5, 0.9, 30],
        )
    )
    assert matched.attribution(f) == dict(
        n=4,
        timeout_incumbent=2,
        at_time_limit=1,
        at_round_limit=1,
        incumbent_at_time_limit=1,
        incumbent_early_round_limit=1,
        incumbent_other=0,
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
    assert (
        status.timeout_incumbent
        == status.incumbent_at_time_limit
        + status.incumbent_early_round_limit
        + status.incumbent_other
    ).all()
    static = status[
        status.final
        & status["pop"].eq("observed")
        & status.h.eq("H3")
        & status.strategy.eq("S0")
        & status.run.eq("repeat")
        & status.seed.eq(pool.seed)
    ]
    assert static.groupby("mult").timeout_incumbent.sum().to_dict() == {1: 121, 2: 56, 4: 33}
    assert static.groupby("mult").incumbent_at_time_limit.sum().to_dict() == {1: 121, 2: 53, 4: 23}
    grouped = status.groupby(["pop", "h", "run", "mult", "seed", "stage", "strategy"]).n.sum()
    assert set(grouped.unique()) == {40, 200}
    assert (len(typed), len(status)) == (336, 504)
    assert len(v[(v.run == "limited") & (v["pop"] == "observed")]) == 12


def test_limited_run_is_separate_and_retains_rare_gains():
    extra = pd.read_csv(ROOT / "pool_trials.csv.gz")
    main = pd.read_csv(ROOT / "trials2.csv.gz", low_memory=False)
    h = main[main.kind.eq("H")]
    pool.validate(extra, h[h.seed.eq(pool.seed) & h.mult.eq(1)])
    assert len(h) == 21600 and h.id.nunique() == 4800
    assert extra.id.nunique() == 960 and extra.final.sum() == 2880
    table = pd.read_csv(ROOT / "display/matched_scores.csv")
    time = table[
        table.final & table["pop"].eq("generated") & table.h.isin(["H1", "H2"])
        & table.metric.eq("time")
    ]
    assert len(time) == 14 and time.n.eq(40).all()
    assert time[time.run.ne("limited")].positive.eq(0).all()
    assert time[time.run.eq("limited")].set_index("h").positive.to_dict() == {"H1": 1, "H2": 0}
    total = table[
        table.final & table["pop"].eq("observed") & table.h.eq("H3")
        & table.seed.eq(pool.seed) & table.mult.eq(1) & table.metric.eq("total")
    ].set_index("run")
    assert total.n.eq(200).all()
    assert total.standardized.round(5).to_dict() == {
        "archived": 0.01915, "repeat": 0.18627, "limited": 0.02189
    }


def test_main_table_reports_joint_intervals_and_unchanged_gate(tmp_path):
    """Verify every number in the three main contrast columns at print precision."""
    tables = import_module("19_r1_tables")
    tables.build(ROOT / "display", tmp_path, True)
    lines = (tmp_path / "T7.md").read_text(encoding="utf8").splitlines()
    assert len(lines) == 10 and "Passes search criterion" in lines[0]
    data = pd.read_csv(ROOT / "h2.csv").set_index(["pop", "h", "contrast"])
    for i, line in enumerate(lines[2:]):
        cells = [x.strip() for x in line.strip("|").split("|")]
        passed = []
        for col, name in enumerate(["total", "form", "time"], 5):
            z = data.loc[("observed" if i < 4 else "generated", f"H{i%4+1}", name)]
            expected = [z["mean"], z.cluster_seed_lo, z.cluster_seed_hi]
            precision = 5 if i % 4 < 2 and name == "time" else 4
            a, b, c = [f"{v:.{precision}f}" for v in expected]
            assert cells[col].replace("−", "-") == f"{a} [{b}, {c}]"
            if z.interpret:
                passed.append(name)
        assert cells[-1] == (", ".join(passed).capitalize() if passed else "None")
