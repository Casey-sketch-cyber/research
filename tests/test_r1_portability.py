"""Guard the distinction between a roster match, an area and a polygon match."""

from importlib import import_module
from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
audit = import_module("22_r1_portability")


def fixture():
    frame = pd.DataFrame({
        "unit_key": ["a", "b", "c"],
        "source": ["D1", "D1", "D2"],
        "group_id": ["t", "t", "w"],
        "nia_m2": [15., 28., 35.],
        "furnishable_area_m2": [10., 20., 28.],
        "n_rooms": [1, 2, 3],
        "exclude_reason": ["excluded", None, None],
        "include": [False, True, True],
        "geometry_hash": [None, "before", "equal"],
        "in_expA_sample": [False, True, True],
        "config_hash": ["config"] * 3,
    })
    meta = dict.fromkeys("system python pandas shapely geos numpy conversion_code_hash".split(), "test")
    meta.update(n=3, selected=2, config_hash="config")
    return frame, meta


def test_discrepancies_cannot_be_counted_as_full_agreement():
    frame, meta = fixture()
    changed = frame.copy()
    changed.loc[0, "nia_m2"] += .01
    changed.loc[1, "geometry_hash"] = "after"
    changed.loc[2, "nia_m2"] += 1e-7
    summary, exceptions = audit.compare(frame, changed.iloc[::-1], meta)
    d1, d2 = summary
    assert d1["area_mismatch"] == d1["hash_mismatch"] == d1["hashes_available"] == 1
    assert d1["selected_matched"] == d1["matched"] == 0
    assert d2["matched"] == d2["selected_matched"] == 1
    assert [e["fields"] for e in exceptions] == ["nia_m2", "geometry_hash"]
    assert [e["selected"] for e in exceptions] == [False, True]


def test_roster_and_configuration_must_be_identical():
    frame, meta = fixture()
    with pytest.raises(ValueError, match="Duplicate"):
        audit.compare(frame, pd.concat([frame, frame]), meta)
    with pytest.raises(ValueError, match="roster"):
        audit.compare(frame, frame.iloc[:-1], meta)
    with pytest.raises(ValueError, match="configuration"):
        audit.compare(frame, frame.assign(config_hash="changed"), meta)
    with pytest.raises(ValueError, match="counts"):
        audit.compare(frame, frame, dict(meta, n=4))
    assert audit.compare(frame, frame, meta)[1] == []


def test_cache_screen_checks_exclusions_and_masks():
    base = pd.DataFrame({
        "unit_key": ["x", "y"], "source": ["D1", "D1"],
        "reason": ["evaluable", "disconnected"], "matched": [True, True],
        "polygon_match": [True, True], "raster_sha256": ["a", "b"],
        "config_hash": ["c", "c"],
    })
    keys = set(base.unit_key)
    changed = base.copy()
    changed.loc[1, "polygon_match"] = False
    stats = audit.screen_counts(base, changed.iloc[::-1], keys, "c")["D1"]
    assert stats == {
        "screened": 2, "screened_exclusions": 1,
        "screened_masks_matching": 2, "screened_polygon_matches": 1,
    }
    for column, value in [
        ("reason", "evaluable"), ("raster_sha256", "a"), ("unit_key", "x"),
        ("matched", False), ("config_hash", "wrong"), ("source", "D3")
    ]:
        one = changed.copy()
        one.loc[1, column] = value
        with pytest.raises(ValueError):
            audit.screen_counts(base, one, keys, "c")
    with pytest.raises(ValueError, match="Duplicate"):
        audit.screen_counts(base, pd.concat([base, base]), keys, "c")


def test_cache_inputs_require_identical_roster_and_environment(tmp_path):
    import json
    import platform
    import numpy as np
    import shapely

    inputs = import_module("18_r1_inputs")
    folder = tmp_path / "results/corpus"
    folder.mkdir(parents=True)
    cache = tmp_path / "data/interim/corpus/c_v"
    cache.mkdir(parents=True)
    desc = dict(
        system=platform.system(), python=platform.python_version(), numpy=np.__version__,
        pandas=pd.__version__, shapely=shapely.__version__, geos=shapely.geos_version_string,
        config_hash="c", conversion_code_hash="v", selected=1, n=2,
    )
    (folder / "conversion.json").write_text(json.dumps(desc))
    roster = pd.DataFrame({
        "unit_key": ["a", "b"], "source": ["D1", "D1"], "in_expA_sample": [True, False]
    })
    roster.to_csv(folder / "corpus_units.csv", index=False)
    done = dict(source="D1", config_hash="c", code_hash="v", records=2)
    (cache / "D1.done.json").write_text(json.dumps(done))
    data = cache / "D1.jsonl"

    def make(ids):
        data.write_text("\n".join(
            json.dumps({"unit": {"unit_key": k, "source": "D1"}}) for k in ids
        ))

    make(["b", "a"])
    values = inputs.converted_units(tmp_path, ["a"], "c")
    assert list(values) == ["a"] and json.loads(values["a"])["unit_key"] == "a"
    with pytest.raises(ValueError, match="sample"):
        inputs.converted_units(tmp_path, ["b"], "c")
    with pytest.raises(ValueError, match="environment"):
        inputs.converted_units(tmp_path, ["a"], "z")
    for bad_ids in [["a"], ["a", "a"], ["x", "a"]]:
        make(bad_ids)
        with pytest.raises(ValueError):
            inputs.converted_units(tmp_path, ["a"], "c")


def test_public_system_checks_preserve_discrepancies_and_every_decision():
    folder = Path("results/r1")
    x = pd.read_csv(folder / "conversion_platforms.csv")
    assert len(x) == 6 and not x.duplicated(["system", "source"]).any()
    assert x.conversion_code_hash.nunique() == x.config_hash.nunique() == 1
    assert set(x.system) == {"Windows", "Linux"}
    assert x.selected.equals(x.screened) and x.selected.equals(x.screened_masks_matching)
    assert x.sample_changed.eq(0).all()
    assert x.selected_matched.equals(x.screened_polygon_matches)
    counts = x.groupby("system").sum(numeric_only=True)
    assert counts.units.eq(64340).all() and counts.selected.eq(2742).all()
    assert counts.matched.to_dict() == {"Windows": 64334, "Linux": 64340}
    for _, g in x.groupby("system"):
        assert g.set_index("source").screened_exclusions.to_dict() == {"D1": 112, "D2": 11, "D3": 0}
    diffs = pd.read_csv(folder / "conversion_exceptions.csv")
    assert len(diffs) == 6 and diffs.system.eq("Windows").all()
    assert diffs.unit_key.is_unique and diffs.unit_key.str.startswith("D1:").all()
    assert diffs.fields.value_counts().to_dict() == {"nia_m2": 4, "geometry_hash": 2}
    assert diffs.loc[diffs.selected, "fields"].tolist() == ["geometry_hash"]
    jobs = pd.read_csv(folder / "allocation.csv")
    assert not set(diffs.unit_key) & set(jobs.unit_key)
