"""Check the print-view archive with a synthetic case, including byte wraparound."""

from importlib import import_module
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
panels = import_module("r1_panels")


@pytest.fixture
def panel_case(tmp_path, monkeypatch):
    """Build input pixels with larger and smaller values than the daytime base."""
    views = {
        "polish/showcase_10_S0_"
        + slot
        + "_cutaway.png": np.array([rgb], dtype=np.uint8)
        for slot, rgb in [
            ("night", [[0, 255, 130], [128, 1, 244]]),
            ("day", [[255, 0, 131], [128, 130, 22]]),
            ("dinner", [[250, 253, 255], [0, 0, 0]]),
        ]
    }
    monkeypatch.setattr(panels, "dimensions", lambda name: (2, 1))
    monkeypatch.setattr(
        panels, "project", lambda path: views[path.relative_to(tmp_path).as_posix()]
    )
    (tmp_path / "panels").mkdir()
    for name, data in panels.package(tmp_path, views):
        (tmp_path / name).write_bytes(data)
    return tmp_path, tmp_path / "restored", views


def test_print_inputs_are_reversible(panel_case):
    root, target, views = panel_case
    assert panels.restore(root, target, views) == len(views)
    for name, src in views.items():
        with Image.open(target / name) as restored:
            assert np.array_equal(src, np.asarray(restored))
        assert np.array_equal(panels.read(target / name), src.astype(np.float32) / 255)
    with pytest.raises(FileExistsError):
        panels.restore(root, target, views)


def test_print_inputs_are_verified(panel_case):
    root, target, views = panel_case
    with pytest.raises(ValueError, match="roster"):
        panels.restore(root, target, [*views, "missing.png"])
    (root / "panels/02.delta").write_bytes(panels.encode(np.zeros((1, 2, 3), np.uint8)))
    with pytest.raises(ValueError, match="Incorrect decoded RGB"):
        panels.restore(root, target, views)


def test_print_panels_stay_in_working_directory(panel_case):
    root, target, views = panel_case
    manifest = root / "panels/index.csv"
    manifest.write_text(
        manifest.read_text(encoding="utf8").replace(
            "panels/01.png", "panels/../01.png"
        ),
        encoding="utf8",
    )
    with pytest.raises(ValueError, match="Unexpected panel path"):
        panels.restore(root, target, views)
