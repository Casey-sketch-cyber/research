"""Adversarial validator fixtures. Set PYTHONPATH to src and tests."""

from copy import deepcopy
from dataclasses import replace
import argparse, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from test_metrics_validator import fixture
from fea.validate import validate_layout
from fea.config import load_config


def _run(path):
    _, h, g, base = fixture()
    c = load_config(path)
    valid = validate_layout(base, g, c, h)
    assert valid["pass"] and valid["fci"] > 0
    rows = []

    def trial(name, size, expected, layout, grid=g):
        z = validate_layout(layout, grid, c, h)
        found = (
            any(v.startswith(expected) for v in z["violations"])
            if expected
            else bool(z["unreachable_items"]) and z["fci"] == 0
        )
        rows.append([name, size, expected, found, not z["pass"], z["fci"]])

    for j in [-5, -3, -1, 1, 3, 6, 9]:
        d = deepcopy(base)
        d["items"].append(
            dict(d["items"][0], instance_id="single_bed#2", x=1.2 + j / 10)
        )
        trial(
            "overlap" if j > 0 else "clearance",
            j / 10 if j > 0 else (6 + j) / 10,
            "body_overlap" if j > 0 else "clearance_collision",
            d,
        )
    d = deepcopy(base)
    d["items"][0]["x"] = 3.0
    trial("outside", 0.9, "body_outside_allowed", d)
    d = deepcopy(base)
    d["items"][0]["states"]["normal"]["night"] = "folded"
    trial("state", None, "invalid_state", d)
    for width in [0, 0.5, 0.55, 0.56, 0.57, 0.58, 0.59, 0.60, 0.70]:
        # Wall across an unfurnished room with a centred opening, inward rounded.
        labels = g.labels.copy()
        y, x = np.array(labels.shape) // 2
        labels[y - 3 : y + 3, :] = 0
        cells = int(np.floor(width / g.resolution + 1e-8))
        labels[y - 3 : y + 3, x : x + cells] = 1
        target = np.zeros_like(labels, bool)
        target[y + 8 : y + 12, :] = True
        trial(
            "path" if width < 0.6 else "control",
            width,
            "fixed_service_unreachable",
            dict(base, items=[], service={}),
            replace(g, labels=labels, service_targets=[target]),
        )
    trial(
        "unreachable",
        None,
        None,
        base,
        replace(g, entrance_extension=np.zeros_like(g.entrance_extension)),
    )
    z = pd.DataFrame(rows, columns="class metres flag detected rejected fci".split())
    z["config_hash"] = hashlib.sha256(
        (str(c) + Path(__file__).read_text()).encode()
    ).hexdigest()
    z.to_csv("results/r1/mutations.csv", index=False)
    z.groupby("class").detected.agg(["size", "mean"]).to_csv("logs/mutations.log")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config/project.yaml")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if not a.dry_run:
        _run(a.config)
