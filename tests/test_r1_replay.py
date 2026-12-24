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
        "path,role,bytes,sha256\nvalues.csv,input,4,"
        + pack.digest(data.read_bytes())
        + "\n"
    )
    manifest.write_text(original, encoding="utf8")
    assert len(replay.inventory()) == 1
    data.write_bytes(b"n\n8\n")
    with pytest.raises(ValueError, match="changed"):
        replay.inventory()
    outside = tmp_path / "values.csv"
    outside.write_bytes(b"n\n6\n")
    manifest.write_text(
        original.replace("values.csv", "../values.csv"), encoding="utf8"
    )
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
    single = data[
        cond & data.household.str.startswith("H1") & data.test_set.eq("D1_test")
    ]
    assert len(single) == 4 and single.n_bound_only.eq(17).all()
    assert single.r2.isna().all() and single.spearman.isna().all()


def test_benchmark_deficit_uses_full_and_conditional_denominators():
    all_pairs, matched, missed = support.deficits()
    assert all_pairs[1] == matched[1] + missed[1] == 200
    assert matched[1] == 189 and missed[1] == 11
    assert matched[4] == "0.0000"
    assert missed[4] == "0.0619"
    assert all_pairs[4] == f"{float(missed[4])*missed[1]/all_pairs[1]:.4f}"
