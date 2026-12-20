"""Guardrails for paired production and bootstrap calculations."""

from importlib import import_module
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from r1_production import settings, schedule, new, trial
from fea.metrics import fci
from fea.households import parse_households

nested = import_module("18_r1_inference").nested
allocation = import_module("18_r1_sample").allocation


def test_size_boundary():
    assert settings(20 + 1e-9) == dict(time_limit_s=120, num_workers=4, anchor_stride_m=0.1)
    assert settings(20.01) == dict(time_limit_s=30, num_workers=1, anchor_stride_m=0.2)


def test_allocation():
    x = pd.DataFrame(dict(source=["D1"] * 5 + ["D2"], band=[20] * 6))
    a = allocation(x, 4)
    assert a.index.is_unique and len(a) == 4 and set(a.head(2).source) == {"D1", "D2"}
    assert a.head(2).equals(allocation(x, 2))


def test_nested_boundary_and_missing():
    full = pd.DataFrame(dict(cell=["a"] * 20, value=[0.125] * 20))
    sample = pd.DataFrame(dict(cell=["a"], r0=[0.1], r1=[0.1], r2=[0.1], shift4=[-0.125]))
    r = nested(full, sample, np.random.default_rng(0), 200)
    assert r["lo"] == pytest.approx(0.125) and not r["interpret"]
    sample["shift4"] = 0.0
    assert nested(full, sample, np.random.default_rng(0), 200)["interpret"]
    with pytest.raises(AssertionError):
        nested(full, sample.assign(cell="b"), np.random.default_rng(0), 200)


def test_normalization():
    for name, h in parse_households(new["households"], new["furniture"]).items():
        for label, alt in trial._variants(h):
            if not label.startswith("night"):
                continue
            model = schedule(new, name, label)
            for v in alt.variants:
                for ds in v.demand.values():
                    for d in ds:
                        assert fci(model, {d.id: 1})["fci"] == pytest.approx(fci(alt, {d.id: 1})["fci"])
