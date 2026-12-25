"""Independent checks on the crossing, bootstrap and trial-integrity code."""

from copy import deepcopy
from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

precision = import_module("18_r1_precision")
inference = import_module("18_r1_inference")


def test_firth_frequency_weights_match_explicit_repetition():
    x = np.repeat(np.arange(8, 21, dtype=float), 3)
    y = (x >= 14).astype(float)
    y[[8, 25]] = 1 - y[[8, 25]]
    mult = np.random.default_rng(13).multinomial(len(x), np.full(len(x), 1 / len(x)), size=71)
    batched = precision.fit_batch(x, y, mult)
    for m, point in zip(mult, batched):
        a, b = precision.firth(np.repeat(x, m), np.repeat(y, m))
        assert point == pytest.approx(-a / b, abs=1e-6)


def test_firth_support_is_not_extrapolated():
    x = np.arange(8, 21, dtype=float)
    y = (x >= 14).astype(float)
    mult = np.ones((2, len(x)), dtype=int)
    mult[1, x < 14] = 0
    ok, invalid = precision.fit_batch(x, y, mult)
    assert np.isfinite(ok) and np.isnan(invalid)
    assert np.isnan(precision.fit_batch(x, 1 - y, mult)).all()
    assert np.isnan(precision.fit_batch(x * 0, y, mult)).all()
    assert precision.intervals(np.array([1.0, 1, 1, 2, 2, np.nan]))["status"] == "reported"
    assert (
        precision.intervals(np.array([1.0, 1, 1, 2, np.nan, np.nan]))["status"]
        == "few_supported_draws"
    )
    assert precision.intervals(np.array([np.nan, 1, 1]))["status"] == "point_unsupported"


def test_intact_clusters_and_source_strata():
    x = pd.DataFrame(dict(source=["D1"] * 3 + ["D2"] * 2, cluster=["a", "a", "b", "a", "b"]))
    m = precision.draws(x, 9, 199)
    assert (m[0] == 1).all() and np.array_equal(m[:, 0], m[:, 1])
    assert np.all(m[:, 0] + m[:, 2] == 2) and np.all(m[:, 3:].sum(axis=1) == 2)
    assert (m[:, 0] != m[:, 3]).any()


def test_nested_site_draws_and_independent_seed_noise():
    full = pd.DataFrame(
        dict(
            source=["D1", "D1", "D2"],
            group_id=["g", "g", "g"],
            unit_key=["u", "v", "w"],
            cell=["a", "b", "c"],
            value=[0.0, 0.1, 0.2],
        )
    )
    t = pd.DataFrame(dict(cell=["a", "b", "c"], r0=0.0, r1=0.0, r2=0.0))
    base = inference.cluster_interval(full, t, np.random.default_rng(0), 200)
    assert base["cluster_seed_lo"] == pytest.approx(0.1) and base[
        "cluster_seed_hi"
    ] == pytest.approx(0.1)
    t.loc[0, "r0"] = 0.06
    perturbed = inference.cluster_interval(full, t, np.random.default_rng(0), 200)
    assert perturbed["cluster_seed_lo"] < 0.1 < perturbed["cluster_seed_hi"]
    assert perturbed["cluster_lo"] == pytest.approx(0.1) == perturbed["cluster_hi"]
    with pytest.raises(AssertionError):
        inference.cluster_interval(full, t.iloc[:2], np.random.default_rng(0), 10)


def test_reject_misaligned_incomplete_or_invalid_search_logs():
    j = dict(kind="H", unit_key="k", household="H3", nia_m2=21.0, id=1)
    r = dict(
        unit_key="k",
        household="H3",
        seed=inference.seed,
        mult=1,
        scenario="base",
        validated=True,
        score=0.8,
        workers=1,
        cap=30,
        tb=0.0,
        objective=20,
        bound=25,
        gap=0.25,
    )
    d = dict(
        job=j,
        rows=[dict(r, stage=s, strategy=k) for s in ["A", "F1"] for k in ["S0", "S1", "S2"]],
    )
    inference.check_rows(j, d)
    for key, value in [
        ("gap", 0),
        ("seed", 3),
        ("strategy", "S0"),
        ("validated", False),
        ("cap", 120),
        ("score", 0.75),
    ]:
        bad = deepcopy(d)
        bad["rows"][-1][key] = value
        with pytest.raises(AssertionError):
            inference.check_rows(j, bad)
    with pytest.raises(AssertionError):
        inference.check_rows(j, dict(d, rows=d["rows"][:-1]))


def test_bracketing_log_respects_the_area_boundary():
    j = dict(kind="E", unit_key="k", household="H4", nia_m2=18.5, id=1, target=0.95)
    rows = []
    for x in (2, 1, 1.5, 1.75):
        for stage in ("A", "F1"):
            rows.append(
                dict(
                    unit_key="k",
                    household="H4",
                    seed=inference.seed,
                    mult=1,
                    scenario="base",
                    strategy="S0",
                    stage=stage,
                    validated=True,
                    score=0.95 if x >= 1.7 else 0.8,
                    cap=30 if x > 1.5 else 120,
                    workers=1 if x > 1.5 else 4,
                    tb=0.0,
                    objective=None,
                    bound=None,
                    gap=None,
                    extra=x,
                )
            )
    inference.check_rows(j, dict(job=j, rows=rows))
    rows[-1]["extra"] = 1.25
    with pytest.raises(AssertionError):
        inference.check_rows(j, dict(job=j, rows=rows))


def test_released_tables_are_complete_and_separate_denominators():
    root = Path("results/r1")
    y = pd.read_csv(root / "production_quality.csv")
    y = y[y.group == "all"]
    assert (y.optimal <= y.gaps).all() and (y.gaps <= y.n).all()
    assert y.n.sum() == 31428
    assert (y.at_bound > y.optimal).all()
    assert (
        len(
            pd.read_csv(root / "expert_full.csv").drop_duplicates(
                ["unit_key", "household", "strategy"]
            )
        )
        == 96
    )
    assert pd.read_csv(root / "rescreen_archive.csv").matched.sum() == 2742
    hk = pd.read_csv(root / "m2_verified.csv")
    assert hk.n.sum() == 5070
    assert hk.filter(like="max_abs").max().max() < 1e-8
    assert len(pd.read_csv(root / "crossings_precision.csv")) == 468
    assert len(pd.read_csv(root / "allocation.csv")) == 7440


def test_population_weighting_and_signed_shift_threshold():
    full = pd.DataFrame(dict(cell=["a"] * 9 + ["b"], value=0.03))
    sample = pd.DataFrame(dict(cell=["a", "b"], r0=0.03, r1=0.03, r2=0.03, shift4=[0.01, 0.12]))
    # Balanced sampling must not turn this into a 0.065 shift.
    answer = inference.nested(full, sample, np.random.default_rng(3), B=200)
    assert answer["shift"] == pytest.approx(0.021)
    assert answer["interpret"]
    # Even a wholly negative shift can be too large in magnitude.
    sample["shift4"] = [-0.04, -0.01]
    answer = inference.nested(full, sample, np.random.default_rng(3), B=200)
    assert answer["shift"] == pytest.approx(-0.037)
    assert not answer["interpret"] and answer["lo"] > 0
    full["value"] = [0.01, -0.01] * 5
    sample["shift4"] = 0.0
    answer = inference.nested(full, sample, np.random.default_rng(3), B=200)
    assert not answer["interpret"] and answer["lo"] < 0 < answer["hi"]


def test_scalar_replay_detects_mislabelled_stages_and_allocation():
    allocation = pd.DataFrame(
        [
            dict(
                unit_key="k",
                household="H4",
                kind="H",
                workers=1,
                id=0,
                z=inference.seed,
                mult=1,
                in_c=True,
                nia_m2=29.5,
                config_hash="assigned",
            )
        ]
    )
    base = allocation.iloc[0].to_dict()
    trial = pd.DataFrame(
        [
            dict(
                base,
                seed=inference.seed,
                scenario="base",
                validated=True,
                score=0.75,
                cap=30,
                tb=0,
                gap=np.nan,
                bound=np.nan,
                objective=np.nan,
                allocation_hash="assigned",
                config_hash="run",
                extra=np.nan,
                stage=stage,
                strategy=strategy,
                final=stage == "F1",
            )
            for stage in ["A", "F1"]
            for strategy in ["S0", "S1", "S2"]
        ]
    )
    inference.check_scalar_trials(trial, allocation)
    for col, value in [
        ("in_c", False),
        ("nia_m2", 29),
        ("final", False),
        ("allocation_hash", "other"),
        ("extra", 0),
    ]:
        changed = trial.copy()
        changed.loc[5, col] = value
        with pytest.raises(AssertionError):
            inference.check_scalar_trials(changed, allocation)
    with pytest.raises(AssertionError):
        inference.check_scalar_trials(trial.iloc[:-1], allocation)
