"""Check the compact numerical archive and independent display calculations."""

import csv
from importlib import import_module
import io
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
pack = import_module("20_r1_release")
replay = import_module("20_r1_replay")
support = import_module("20_r1_support")


def test_selection_round_trip_and_eligibility(tmp_path):
    data = tmp_path / "corpus_units.csv"
    data.write_text(
        'unit_key,include,nia_m2,ignored\n"ad,09",True,18.000000000000002,zero\n'
        "B,False,32.1,one\nA,True,19.9999,two\n",
        encoding="utf8",
    )
    projected = pack.select(data, "unit_key nia_m2").decode()
    assert list(csv.reader(io.StringIO(projected))) == [
        ["unit_key", "nia_m2"],
        ["ad,09", "18.000000000000002"],
        ["A", "19.9999"],
    ]
    with pytest.raises(ValueError):
        pack.select(data, "unit_key missing")


def test_replay_rejects_mutations_or_paths_outside_root(tmp_path, monkeypatch):
    root = tmp_path / "release"
    root.mkdir()
    monkeypatch.setattr(replay, "ROOT", root)
    data = root / "values.csv"
    data.write_bytes(b"n\n6\n")
    manifest = root / "FILE_CHECKSUMS.csv"
    original = (
        "path,role,bytes,sha256\nvalues.csv,input,4," + pack.digest(data.read_bytes()) + "\n"
    )
    manifest.write_text(original, encoding="utf8")
    assert len(replay.inventory()) == 1
    data.write_bytes(b"n\n8\n")
    with pytest.raises(ValueError, match="changed"):
        replay.inventory()
    outside = tmp_path / "values.csv"
    outside.write_bytes(b"n\n6\n")
    manifest.write_text(original.replace("values.csv", "../values.csv"), encoding="utf8")
    with pytest.raises(ValueError, match="changed"):
        replay.inventory()


def test_supplementary_kit_and_area_grid():
    library = support.library()
    assert len(library) == 23
    assert sum(q[1] == "static" for q in library) == 9
    selected = support.selection()
    assert [r[1] for r in selected] == ["Compact commuter kit", "Larger couple kit"]
    rows = support.scenarios()
    assert [r[0] for r in rows[:13]] == list(range(8, 21))
    grid = np.array([[int(cell.split("/")[0]) for cell in r[1:]] for r in rows[:13]])
    assert ((grid >= 0) & (grid <= 30)).all()
    assert grid[:, [2, 3, 7, 8]].sum(axis=0).tolist() == [246, 184, 132, 154]


def test_model_denominators_and_undefined_correlations():
    data = pd.read_csv("results/r1/display/model_performance.csv")
    assert len(data) == 144
    sizes = data.test_set.map({"D1_test": 172, "D2_external": 873, "D3_external": 510})
    assert (data.n_evaluated + data.n_bound_only).eq(sizes).all()
    assert (data.n_bound_violations <= data.n_bound_only).all()
    cond = data.target.eq("saving_m2")
    assert data.loc[cond, "roc_auc"].isna().all()
    single = data[cond & data.household.str.startswith("H1") & data.test_set.eq("D1_test")]
    assert len(single) == 4 and single.n_bound_only.eq(17).all()
    assert single.r2.isna().all() and single.spearman.isna().all()


def test_benchmark_deficit_uses_full_and_conditional_denominators():
    all_pairs, matched, missed = support.deficits()
    assert all_pairs[1] == matched[1] + missed[1] == 200
    assert matched[1] == 189 and missed[1] == 11
    assert matched[4] == "0.0000"
    assert missed[4] == "0.0619"
    assert all_pairs[4] == f"{float(missed[4])*missed[1]/all_pairs[1]:.4f}"


def test_site_cap_and_unequal_allocation_rebuild(tmp_path):
    support.selection_checks(tmp_path)
    sites = pd.read_csv(tmp_path / "site_cap.csv").set_index("site_size")
    assert sites.loc["one_to_five", "unselected"] == 0
    assert sites.loc["six_or_more", "selected"] == 5 * sites.loc["six_or_more", "sites"]
    assert (sites.eligible.sum(), sites.selected.sum()) == (2327, 1348)
    cells = pd.read_csv(tmp_path / "sample_allocation.csv")
    assert len(cells) == 11
    assert not cells.duplicated(["source", "band"]).any()
    groups = cells.groupby("pop")
    assert groups.full.sum().to_dict() == {"observed": 2109, "generated": 510}
    assert groups.h2.sum().to_dict() == {"observed": 200, "generated": 40}
    assert groups.c2.sum().to_dict() == {"observed": 80, "generated": 20}
    np.testing.assert_allclose(groups.population_weight.sum(), 1)
    np.testing.assert_allclose(cells.population_weight, cells.full / groups.full.transform("sum"))


def test_display_preserves_direction_and_nonzero_counts():
    plates = import_module("21_r1_timed")
    assert plates.fmt(np.nan) == "—"
    assert plates.fmt(-0.000038).startswith("−")
    assert float(plates.fmt(-0.000038).replace("−", "-")) == pytest.approx(-0.000038)
    assert plates.fmt(-1e-15) == "0.0000"
    assert plates.pc(0) == "0.0%" and plates.pc(1) == "100.0%"
    assert plates.pc(0.0003) == "<0.1%" and plates.pc(0.9997) == ">99.9%"
    with pytest.raises(AssertionError):
        plates.pc(1.1)


def test_scaling_uses_successful_endpoint_and_keeps_failures(monkeypatch):
    inference = import_module("18_r1_inference")
    data = []
    for key, index, path in [
        ("A", 1.5, [(2, 1), (1, 0), (1.5, 1), (1.25, 0)]),
        ("B", 7.5, [(2, 0), (4, 0), (6, 0), (8, 1), (7, 0), (7.5, 1), (7.25, 0)]),
        (
            "C",
            10,
            [(k, int(k == 20)) for k in range(2, 21, 2)] + [(19, 0), (19.5, 0), (19.75, 0)],
        ),
        ("D", 5, [(k, 0) for k in range(2, 21, 2)]),
    ]:
        for extra, succeeds in path:
            data.append(
                dict(
                    household="H3",
                    unit_key=key,
                    index=index,
                    target=1,
                    score=succeeds,
                    extra=extra,
                )
            )
    captured = {}
    monkeypatch.setattr(
        inference, "save", lambda name, rows: captured.update({name: pd.DataFrame(rows)})
    )
    inference.e2(pd.DataFrame(data))
    pairs = captured["e2_pairs"].set_index("unit_key")
    assert pairs.loc["A", "extra"] == 1.5 and pairs.loc["B", "extra"] == 7.5
    assert pairs.loc["C", "extra"] == 20 and not pairs.loc["C", "censored"]
    assert np.isnan(pairs.loc["D", "extra"]) and pairs.loc["D", "censored"]
    res = captured["e2"].iloc[0]
    assert (res.n, res.matched, res.censored) == (4, 3, 1)
    assert res.rho == pytest.approx(1) and res.mae == pytest.approx(10 / 3)
    assert res.within_2m2 == 2 and res.median_curve == 7.5


def test_original_views_are_checked_before_embedding(tmp_path, monkeypatch):
    manifest = tmp_path / "VIEW_CHECKSUMS.csv"
    manifest.write_bytes(pack.external_checksums())
    monkeypatch.setattr(replay, "ROOT", tmp_path)
    views = replay.checked_views(Path("results/renders3d"))
    assert len(views) == 20 and set(views) == set(pack.source_views())
    assert sum("showcase_18" in name for name in views) == 6
    assert sum("cutaway" in name for name in views) == 6
    assert sum("detail" in name for name in views) == 2
    manifest.write_bytes(manifest.read_bytes().replace(b"polish/", b"absent/", 1))
    with pytest.raises(ValueError, match="missing or changed"):
        replay.checked_views(Path("results/renders3d"))


def test_evidence_index_separates_historical_and_repeated_analyses():
    writer = import_module("18_r1_writing")
    book = writer.Index(untimed=True)
    text = book.build()
    assert len(book.sources) >= 45
    assert all(path.is_file() for path in book.sources)
    assert all(row.count("|") == 4 for row in text.splitlines() if " | " in row)
    assert "expert_full.csv" in text and "no human scores" in text
    assert "m2_ranges.csv" in text and "crossings_precision.csv" in text
    assert "entrance_recovery.csv" not in text
    assert "uncertainty.csv" not in text and "weight_bounds.csv" not in text


def test_generated_grids_share_eleven_areas_and_reject_raster_changes():
    geometry = import_module("20_r1_geometry")
    generated = pd.read_csv("results/r1/generated_grids.csv")
    main = pd.read_csv("results/corpus/expA_sample.csv").query("source == 'D3'")
    hk = pd.read_csv("results/scenario_hk/frozen_shells.csv")
    masks = pd.read_csv("results/r1/raster_checks.csv").query("source == 'D3'")
    programs = ["primary_D3", "hk_grid", "shared"]
    x = generated.drop(columns=programs)
    checked = geometry.check_membership(x, main, hk, masks)
    pd.testing.assert_frame_equal(checked[programs], generated[programs])
    assert len(checked) == 570 and checked.shared.sum() == 330
    assert checked[checked.shared].area_m2.nunique() == 11
    assert set(checked[~checked.primary_D3].area_m2) == {17, 19}
    assert checked.groupby("area_m2")["shape"].nunique().eq(30).all()
    masks = masks.copy()
    masks.loc[masks.index[0], "raster_sha256"] = "different"
    with pytest.raises(AssertionError):
        geometry.check_membership(x, main, hk, masks)


def test_guide_links_to_an_exact_release_if_specified():
    guide = Path("docs/r1_dataset/README.md").read_bytes()
    assert pack.source_guide(guide, None) == guide
    commit = "42" * 20
    stamped = pack.source_guide(guide, commit)
    assert stamped.count(b"/tree/" + commit.encode() + b")") == 1
    with pytest.raises(ValueError, match="full analysis"):
        pack.source_guide(guide, "main")
    with pytest.raises(ValueError, match="one study repository link"):
        pack.source_guide(stamped, commit)


def test_kit_check_excludes_both_development_sets_and_equalizes_sizes():
    study = import_module("19_r1_summaries")
    baseline = pd.read_csv("results/g3_review/hong_kong/cases.csv")
    kits = pd.read_csv("results/g3_review_k3/hk_kit_cases.csv")
    raw = pd.concat([kits, baseline], ignore_index=True)
    raw["h"] = raw.household.str[:2]
    active = pd.read_csv("results/expK/active_shell_sets.csv")
    summaries = study.kit_reuse(raw, active)
    assert len(summaries) == 16
    for row in summaries.itertuples():
        low, high = map(int, row.band.split("-"))
        cohort = raw[
            raw.h.eq(row.h)
            & raw.strategy.isin([row.kit, "S2_kit"])
            & raw.area_m2.between(low, high)
        ].copy()
        if row.sample == "omit_45":
            cohort = cohort[~cohort.unit_key.isin(active.unit_key)]
        assert len(cohort) == 2 * row.n
        if row.band == "8-20":
            assert row.n == (390 if row.sample == "full" else 345)
        for label, strategy in [("kit", row.kit), ("catalogue", "S2_kit")]:
            group = cohort[cohort.strategy.eq(strategy)]
            weight = 1.0 / group.area_m2.map(group.area_m2.value_counts())
            assert weight.sum() == pytest.approx(row.sizes)
            assert np.average(group.fciq, weights=weight) == pytest.approx(
                getattr(row, label + "_q")
            )
            assert np.average(
                group.fciq >= 0.95 - 1e-9, weights=weight
            ) == pytest.approx(getattr(row, label + "_share"))
        assert row.delta_q == pytest.approx(row.kit_q - row.catalogue_q)
        assert row.delta_share == pytest.approx(row.kit_share - row.catalogue_share)
    with pytest.raises(ValueError, match="cohorts"):
        study.kit_reuse(raw, active.iloc[1:])
    with pytest.raises(ValueError, match="Complete matched"):
        study.kit_reuse(raw.iloc[1:], active)
    with pytest.raises(ValueError, match="Complete matched"):
        study.kit_reuse(raw[raw.strategy.ne("S2_kit")], active)
