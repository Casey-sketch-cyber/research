"""Check raster alignment, exact grouping, and cluster resampling."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
groups = import_module("27_r1_groups")


def test_label_layers_are_centered_without_stretching():
    a = groups.raster({"bedroom": box(0, 0, 6, 3), "window": box(0, 0, 6, 3)}, 8)
    b = groups.raster(
        {
            "bedroom": box(1, 1, 13, 7),
            "window": box(1, 1, 13, 7),
            "land": box(-100, -100, 100, 100),
        },
        8,
    )
    assert np.array_equal(a, b) and a.sum() == 64
    assert a[groups.LAYERS.index("bedroom"), 2:6].all()
    c = groups.raster({"bedroom": box(0, 0, 8, 8), "wall": box(0.5, 0.5, 2.5, 2.5)}, 8)
    assert c[groups.LAYERS.index("wall")].sum() == 9
    with pytest.raises(ValueError):
        groups.raster({"inner": box(0, 0, 8, 8)}, 8)


def test_scan_matches_complete_enumeration():
    rng = np.random.default_rng(33)
    side = 16
    sample = rng.random((len(groups.LAYERS), side, side)) < 0.14
    data = [p.copy() for p in groups.orientations(sample)]
    for number in [3, 24, 47, 80, 192]:
        x = sample.copy()
        flip = rng.choice(x.size, size=number, replace=False)
        x.ravel()[flip] ^= True
        data.append(x)
    data.append(np.roll(sample, 1, 0))
    keys = [f"k{i:02d}" for i in range(len(data))]
    metadata, links = groups.scan(zip(keys, data), side)
    observed = {
        (r.key_a, r.key_b): (r.intersection, r.union) for r in links.itertuples()
    }
    expected = {}
    for i, first in enumerate(data):
        for j in range(i + 1, len(data)):
            b = data[j]
            hits = max(np.logical_and(a, b).sum() for a in groups.orientations(first))
            total = first.sum() + b.sum() - hits
            if hits / total >= 0.9:
                expected[(keys[i], keys[j])] = (hits, total)
    assert len(metadata) == len(data) and observed == expected
    assert len(expected) >= 28 and all(keys[-1] not in pair for pair in expected)


def test_threshold_and_transitive_links():
    m = np.zeros((len(groups.LAYERS), 8, 8), bool)
    m[3, 0, 0:8] = True
    m[3, 1, :2] = True
    lower = m.copy()
    lower[3, 1, 1] = False
    lower2 = lower.copy()
    lower2[3, 1, 0] = False
    _, links = groups.scan([("a", m), ("b", lower), ("c", lower2)], 8)
    assert list(links[["intersection", "union"]].iloc[0]) == [9, 10] and len(links) == 1
    mf = pd.DataFrame({"unit_key": ["a", "b", "c", "d"], "memberships": [19] * 4})
    edges = pd.DataFrame(
        [(8, "a", "b", 18, 20, 0), (8, "b", "c", 18, 20, 1)], columns=groups.EDGE
    )
    assert groups.components(mf, edges) == {"a": "a", "b": "a", "c": "a", "d": "d"}
    bad = edges.copy()
    bad.loc[0, "intersection"] = 17
    with pytest.raises(ValueError):
        groups.components(mf, bad)
    with pytest.raises(ValueError):
        groups.components(mf, pd.concat([edges, edges]))


def test_multiplicity_and_bedroom_support():
    cases = pd.DataFrame(
        {
            "unit_key": ["a", "b", "c", "d"],
            "places": [1, 1, 2, 2],
            "band": [1] * 4,
            "n_rooms": [1] * 4,
            **{k: [0, 0.5, 0.5, 1] for k in groups.bed.OUTCOMES},
        }
    )
    mapping = {"a": "a", "b": "a", "c": "c", "d": "c"}
    w = groups.multiplicity(cases, mapping, 1000)
    assert np.array_equal(w[:, 0], w[:, 1]) and np.array_equal(w[:, 2], w[:, 3])
    assert set(w[:, 0]) == {0, 1, 2}
    out = groups.cluster_bedrooms(cases, mapping, reps=1000)
    assert out.valid.eq(((w[:, 0] > 0) & (w[:, 2] > 0)).sum()).all()
    assert out.lo.isna().all() and out.hi.isna().all() and out.difference.eq(0.5).all()
    with pytest.raises(ValueError, match="without a sampling group"):
        groups.multiplicity(cases, {"b": "a"}, 10)


def test_singleton_is_the_observed_control():
    seeds = groups.read(groups.R / "h2_seed.csv")
    ref = groups.read(groups.R / "h2.csv").set_index(["pop", "h", "contrast"])
    full = groups.h2.score_frame()
    keys = full.loc[full.source == "D2", "unit_key"].unique()
    actual = groups.cluster_contrasts(full, seeds, ref, {k: k for k in keys})
    groups.check_singleton(actual, ref)


def test_reject_archive_before_reading(tmp_path):
    p = tmp_path / "resplan.zip"
    p.write_bytes(b"wrong archive")
    with pytest.raises(ValueError, match="Unexpected ResPlan"):
        groups.from_source(p, set())


def test_published_group_checks_are_reproducible():
    groups.main(verify=True)
    counts = groups.read(groups.R / "group_counts.csv").set_index("side")
    cases = groups.read(groups.R / "group_criterion.csv")
    effects = groups.read(groups.R / "group_contrasts.csv")
    assert set(counts.index) == {0, 64, 128} and counts.n.eq(873).all()
    for scale in groups.SIDES:
        c = counts.loc[scale]
        assert c.pairs == 873 * 872 // 2 and c.links >= c.n - c.groups
        assert c.linked - c.multiple == c.n - c.groups
    assert len(cases) == 24 and len(effects) == 36
    assert effects.groupby(["h", "contrast"])["mean"].nunique().eq(1).all()
    assert cases.valid.le(cases.draws).all()
    assert ((cases.valid >= 1600) == (cases.lo.notna() & cases.hi.notna())).all()
    assert cases.loc[cases.valid < 1600, ["lo", "hi"]].isna().all().all()
    assert (cases.loc[~cases.adjusted, "valid"] == 2000).all()
