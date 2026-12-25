"""Study archive checks must also apply when there is no local manifest."""

from importlib import import_module
import hashlib
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
download = import_module("01_download")


def test_verify_preplaced_archives(tmp_path, monkeypatch):
    resource = {"dataset": "D2", "file": "resplan/ResPlan.zip", "url": "unused"}
    name = resource["file"]
    path = tmp_path / name
    path.parent.mkdir()
    path.write_bytes(b"test file")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    prior = {name: {"sha256": sha, "date": "kept"}}
    for manifest in ({}, prior):
        with pytest.raises(ValueError, match="study version"):
            download.acquire(resource, tmp_path, manifest, True, "config")
    monkeypatch.setitem(download.STUDY_SHA256, name, sha)
    assert download.acquire(resource, tmp_path, {}, True, "config")["sha256"] == sha
    assert download.acquire(resource, tmp_path, prior, True, "config")["date"] == "kept"


def test_other_files_still_require_manifest(tmp_path):
    resource = {"dataset": "other", "file": "unknown.zip", "url": "unused"}
    (tmp_path / resource["file"]).write_bytes(b"sample")
    with pytest.raises(ValueError, match="no verification manifest"):
        download.acquire(resource, tmp_path, {}, True, "config")
