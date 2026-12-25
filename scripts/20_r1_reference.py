"""Recompute the five within-population area mappings from the case scores.

The archived analysis considered additional reference populations and methods.
Only matched reference and target populations with the 2 m² primary mapping
are used by the article tables and figures. Reconstruct these records in a
separate folder, without modifying the original result tables.
"""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

from phase07_p1_area import fit_reference, gain_summary, paired_gain
from phase07_statistics import interval

A = Path("results/expA_f1")
METHOD = "median_bin_cummax"
TARGET = "median_delta_ea_identified_positive_m2"


def reference(g):
    return fit_reference(g.nia_m2, g.S0, METHOD)


def draw_interval(q, pool, h, config):
    """Reproduce the archived resampling stream for the matched-population index."""
    suffix = int(hashlib.sha256(("P1:" + pool + h).encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(config["seed"] + suffix)
    opts = config["experiments"]["bootstrap"]
    x = q.nia_m2.to_numpy()
    a, b = q.S0.to_numpy(), q.S2.to_numpy()
    n = len(x)
    vals = np.full(opts["n"], np.nan)
    for i in range(opts["n"]):
        k = rng.integers(0, n, size=n)
        z = paired_gain(fit_reference(x[k], a[k], METHOD), a[k], b[k])
        sub = z["identified_positive_area_gain"]
        if sub.any():
            vals[i] = np.median(z["delta_ea_m2"][sub])
    return interval(vals, opts["ci"])


def compare(root, archive):
    """Check all reproduced entries against the original stored observations."""
    for stem, extra in [
        ("f0_curves", ["area_m2"]),
        ("paired_equivalent_area", ["unit_key"]),
        ("area_gain_summary", []),
    ]:
        old = pd.read_csv(archive / (stem + ".csv"), low_memory=False)
        new = pd.read_csv(root / (stem + ".csv"), low_memory=False)
        old = old[old.method == METHOD]
        if "pooling" in old:
            old = old[old.pooling == old.reference_pooling]
        if "stratum" in old:
            old = old[old.stratum == "overall"]
        keys = ["reference_pooling", "household", *extra]
        assert not old.duplicated(keys).any() and not new.duplicated(keys).any()
        assert len(new) == len(old)
        pd.testing.assert_frame_equal(
            old[new.columns].sort_values(keys).reset_index(drop=True),
            new.sort_values(keys).reset_index(drop=True),
            rtol=0,
            atol=1e-7,
            check_dtype=False,
            check_exact=False,
        )
        print(stem, len(new), "rows agree")


def main(root):
    root.mkdir(exist_ok=True, parents=True)
    originals = A / "analysis_p1"
    if (
        root.resolve() == originals.resolve()
        and (originals / "package_acceptance.json").exists()
    ):
        raise ValueError("Use a new output folder to protect the original archive")
    cfg = json.loads((A / "config_snapshot.json").read_text(encoding="utf8"))
    x = pd.read_csv(A / "solutions.csv", low_memory=False)
    p = x.pivot(
        index=["unit_key", "household", "nia_m2", "source"],
        columns="strategy",
        values="fci_validator",
    ).reset_index()
    assert (
        len(p) == 10476
        and p[["S0", "S1", "S2"]].notna().all().all()
        and x.validator_pass.all()
    )
    curves, paired, overall = [], [], []
    for pool, subset in [
        *p.groupby("source"),
        ("pooled", p),
        ("real_plans", p[p.source != "D3"]),
    ]:
        for h, g in subset.groupby("household"):
            g = g.sort_values("unit_key").reset_index(drop=True)
            ref = reference(g)
            z = paired_gain(ref, g.S0.to_numpy(), g.S2.to_numpy())
            index = dict(reference_pooling=pool, household=h, method=METHOD)
            curves.append(
                pd.DataFrame(
                    dict(
                        **index,
                        area_m2=ref["area"],
                        fitted_fci_S0=ref["capacity"],
                        reference_n_units=len(g),
                        reference_min_nia_m2=g.nia_m2.min(),
                        reference_max_nia_m2=g.nia_m2.max(),
                    )
                )
            )
            paired.append(
                g[["unit_key", "source", "nia_m2", "S0", "S1", "S2"]].assign(
                    pooling=pool, **index, **z
                )
            )
            stats = gain_summary(z)
            ci = (
                draw_interval(g, pool, h, cfg)
                if stats[TARGET] is not None
                else (None, None, 0, "point_not_identified_or_insufficient_units")
            )
            summary = dict(
                pooling=pool,
                **index,
                stratum="overall",
                bootstrap_resamples=cfg["experiments"]["bootstrap"]["n"],
                **stats,
            )
            for label, v in zip(
                ["ci_lo", "ci_hi", "successful_bootstraps", "ci_status"], ci
            ):
                summary[TARGET + "_" + label] = v
            overall.append(summary)
    pd.concat(curves, ignore_index=True).to_csv(root / "f0_curves.csv", index=False)
    pd.concat(paired, ignore_index=True).to_csv(
        root / "paired_equivalent_area.csv", index=False
    )
    pd.DataFrame(overall).to_csv(root / "area_gain_summary.csv", index=False)
    print("Recomputed", len(overall), "primary reference mappings", flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--verify-against", type=Path)
    p.add_argument("--dry-run", action="store_true")
    from r1_release_run import options

    a = options(p, "20_r1_reference")
    if not a.dry_run:
        main(a.out)
        if a.verify_against:
            compare(a.out, a.verify_against)
