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
