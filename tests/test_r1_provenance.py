"""Guard the provider join, exclusions and separation from the primary analysis."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
provenance = import_module("26_r1_provenance")
R = Path("results/r1")


def test_rejects_unmatched_provider_release(tmp_path):
    invalid = tmp_path / "split.json"
    invalid.write_text('{"augmented":[]}', encoding="utf8")
    with pytest.raises(ValueError, match="Unexpected ResPlan"):
        provenance.provider_keys(invalid, pd.DataFrame())


def test_provider_counts_and_restricted_arms():
    flags = pd.read_csv(R / "d2_augmented_keys.csv")
    assert flags.unit_key.is_unique and flags.split_sha256.eq(provenance.SPLIT).all()
    assert flags.unit_key.str.fullmatch("D2:[a-f0-9]{20}").all()
    dropped = set(flags.unit_key)
    cohort = provenance.h2.score_frame()
    roster = pd.read_csv("results/corpus/corpus_units.csv", low_memory=False).query(
        "source=='D2'"
    )
    counts = provenance.source_groups(roster, dropped, cohort).set_index("stage")
    assert (
        counts.at["eligible", "augmented"] == 7
        and counts.at["screen_fail", "augmented"] == 2
    )
    assert (
        counts.at["HCEI", "augmented"] == counts.at["sampled_layouts", "augmented"] == 0
    )
    assert counts.at["retained", "unmarked"] == 868
    cases = cohort.loc[~cohort.unit_key.isin(dropped) & cohort.source.ne("D3")]
    assert cases.unit_key.nunique() == 2104 and len(cases) == 8416
    check = pd.read_csv(R / "d2_contrasts.csv")
    full = check.query("cohort=='original'").drop(columns="cohort")
    primary = pd.read_csv(R / "h2.csv").query("pop=='observed'").drop(columns="pop")
    pd.testing.assert_frame_equal(
        full.reset_index(drop=True), primary.reset_index(drop=True)
    )
    assert check.sampled.eq(200).all()
    rest = check.query("cohort=='omit_augmented'").set_index(["h", "contrast"])
    assert len(rest) == 12 and rest.n.eq(2104).all()
    for h, g in cases.groupby("household"):
        for label, (larger, smaller) in provenance.h2.contrasts.items():
            r = rest.loc[(h[:2], label)]
            assert r["mean"] == pytest.approx(
                g[larger].mean() - g[smaller].mean(), abs=1e-11
            )
            for name, low, high in [
                ("interpret", "lo", "hi"),
                ("cluster_gate", "cluster_seed_lo", "cluster_seed_hi"),
            ]:
                gate = (r[low] > 0 or r[high] < 0) and abs(r["mean"]) > max(
                    abs(r.shift_lo), abs(r.shift_hi)
                )
                assert r[name] == gate


def test_restricted_areas_and_bedroom_estimates_are_recomputed():
    marked = set(pd.read_csv(R / "d2_augmented_keys.csv").unit_key)
    frame = provenance.h2.score_frame()
    results = provenance.points(frame.loc[~frame.unit_key.isin(marked)])
    stored = pd.read_csv(R / "d2_area.csv").query("cohort=='omit_augmented'")
    pd.testing.assert_frame_equal(
        results, stored[results.columns].reset_index(drop=True), atol=1e-7
    )
    assert results.median_lower.eq(0).all() and results.median_upper.eq(0).all()
    assert results.loc[results.h == "H1", "median"].isna().all()
    beds = pd.read_csv(R / "bedroom_cohort.csv")
    x = beds[~beds.unit_key.isin(marked)]
    raw = pd.read_csv(R / "d2_criterion.csv")
    actual = raw.loc[(raw.cohort == "omit_augmented") & ~raw.adjusted].set_index(
        "outcome"
    )
    assert actual.compared.eq(868).all()
    for label in actual.index:
        np.testing.assert_allclose(
            actual.at[label, "difference"],
            x.loc[x.places >= 2, label].mean() - x.loc[x.places < 2, label].mean(),
        )
