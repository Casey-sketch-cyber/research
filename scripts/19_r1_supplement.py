"""Matched optimizer comparisons and supplementary design sensitivities.

Reconstruct the point estimates from the accepted cases. For the small
diagnostic subsamples, use the same Firth crossing and bootstrap support
rules as for the full corpus. The original unpenalized fits are not inputs.
"""

from __future__ import annotations

from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd

from phase07_p1_area import fit_reference, paired_gain, gain_summary

CI = import_module("18_r1_precision")
R = Path("results")
OUT = R / "r1" / "display"
CONDITIONS = [
    ("clearance_scale", "0.8", "Clearance × 0.8"),
    ("clearance_scale", "1.2", "Clearance × 1.2"),
    ("walking_width", "0.9", "Path width 0.90 m"),
    ("resolution_m", "0.05", "Grid 0.05 m"),
    ("resolution_m", "0.2", "Grid 0.20 m"),
    ("time_limit_s", "30", "Time limit 30 s"),
    ("time_limit_s", "60", "Time limit 60 s"),
    ("time_limit_s", "120", "Time limit 120 s"),
    ("drop_one", "drop_leaf_table", "Drop-leaf table"),
    ("drop_one", "extendable_table", "Extendable table"),
    ("drop_one", "fold_down_desk", "Fold-down desk"),
    ("drop_one", "sofa_bed", "Sofa bed"),
    ("drop_one", "wall_bed_single", "Single wall bed"),
    ("drop_one", "wall_bed_double", "Double wall bed"),
    ("drop_one", "wall_bed_over_sofa", "Wall bed over sofa"),
]
KEY = ["unit_key", "household"]


def benchmark(sol):
    raw = pd.read_csv(R / "expB/algorithms.csv")
    x = raw.pivot(index=KEY, columns="algorithm", values="fci_validator")
    base = sol[sol.strategy == "S2"].set_index(KEY).loc[x.index]
    x["production"] = base.fci_validator
    assert not x.isna().any().any() and len(x) == 200
    x["highest_score"] = x.max(axis=1)
    x["deficit"] = x.highest_score - x.production
    x["matches_highest"] = x.deficit <= 1e-9
    x["difference_vs_annealing"] = x.production - x.simulated_annealing
    x["production_seconds"] = sol.groupby(KEY).solve_time_s.sum().loc[x.index]
    bench = []
    for name, block in raw.groupby("algorithm"):
        assert len(block) == 200 and block.valid.all()
        bench.append(
            dict(
                method=name,
                n=len(block),
                n_valid=block.valid.sum(),
                mean=block.fci_validator.mean(),
                median=block.fci_validator.median(),
                runtime_mean=block.runtime_s.mean(),
                runtime_median=block.runtime_s.median(),
            )
        )
    missed = ~x.matches_highest
    bench.append(
        dict(
            method="production",
            n=len(x),
            n_valid=base.validator_pass.sum(),
            mean=x.production.mean(),
            median=x.production.median(),
            runtime_mean=x.production_seconds.mean(),
            runtime_median=x.production_seconds.median(),
            n_tied_or_best=x.matches_highest.sum(),
            n_below_best=missed.sum(),
            mean_deficit_all=x.deficit.mean(),
            mean_deficit_if_below=x.loc[missed, "deficit"].mean(),
            difference_vs_annealing=x.difference_vs_annealing.mean(),
        )
    )
    pd.DataFrame(bench).to_csv(OUT / "benchmark_summary.csv", index=False)
    x.reset_index().to_csv(OUT / "benchmark_pairs.csv", index=False)
    print("Benchmark, n below highest:", missed.sum(), "of", len(x))


def wide(x):
    return (
        x.pivot(
            index=["unit_key", "source", "nia_m2"],
            columns="strategy",
            values="fci_validator",
        )
        .sort_index()
        .reset_index()
    )


def estimates(p, ref, weights):
    """Three strategies for one schedule, sample and condition."""
    m = gain_summary(paired_gain(ref, p.S0.to_numpy(), p.S2.to_numpy()))
    ok0 = (p.S0 >= 0.95 - 1e-9).astype(float).to_numpy()
    ok2 = (p.S2 >= 0.95 - 1e-9).astype(float).to_numpy()
    x = p.nia_m2.to_numpy()
    left = CI.fit_batch(x, ok0, weights)
    right = CI.fit_batch(x, ok2, weights)
    out = dict(
        n=len(x),
        adequate_S0=ok0.mean(),
        adequate_S2=ok2.mean(),
        mean_fci_S2=p.S2.mean(),
        mean_form_effect=(p.S1 - p.S0).mean(),
        mean_time_effect=(p.S2 - p.S1).mean(),
        mean_total=(p.S2 - p.S0).mean(),
        n_identified_positive=m["n_identified_positive_gains"],
        median_saving_m2=m["median_delta_ea_identified_positive_m2"],
    )
    for s, arr in [("S0", left), ("S2", right), ("delta", left - right)]:
        for k, v in CI.intervals(arr).items():
            out[s + "_" + k] = v
    return out, left - right


def subtract(a, b):
    return np.nan if a is None or b is None else a - b


def sensitivity(sol, seed=20261105, reps=1000):
    """Use all case records, including structurally inaccessible zero-score cases."""
    cases = pd.read_csv(
        R / "ablations/cases.csv", dtype={"value": str}, low_memory=False
    )
    assert (cases.validator_pass == ~cases.structural_unreachable).all()
    assert (cases.loc[cases.structural_unreachable, "fci_validator"] == 0).all()
    cases = cases[cases["sample"].isin(["fixed50", "B200"])].copy()
    groups = pd.read_csv(R / "corpus/expA_sample.csv").set_index("unit_key").group_id
    ref = {
        h: fit_reference(g.nia_m2, g.fci_validator)
        for h, g in sol[sol.strategy == "S0"].groupby("household")
    }
    rows = []
    for (sample, h), frame in cases.groupby(["sample", "household"]):
        base = wide(frame[frame.ablation == "production"])
        base["cluster"] = base.unit_key.map(groups).where(
            base.source != "D2", base.unit_key
        )
        weights = CI.draws(base, seed, reps)
        control, ref_cross = estimates(base, ref[h], weights)
        for index, (kind, value, name) in enumerate(CONDITIONS):
            sub = frame[(frame.ablation == kind) & (frame.value == value)]
            if sub.empty:
                continue
            p = wide(sub)
            assert p.unit_key.equals(base.unit_key) and not p.isna().any().any()
            np.testing.assert_allclose(p.nia_m2, base.nia_m2, rtol=0, atol=1e-8)
            comp, cross = estimates(p, ref[h], weights)
            change = CI.intervals(cross - ref_cross)
            row = dict(
                sample=sample,
                household=h,
                condition_id=index,
                ablation=kind,
                value=value,
                label=name,
                seed=seed,
                n_structural_zero=int(
                    sub.loc[sub.strategy == "S2", "structural_unreachable"].sum()
                ),
                **comp,
            )
            for k in [
                "adequate_S0",
                "adequate_S2",
                "mean_fci_S2",
                "mean_form_effect",
                "mean_time_effect",
                "mean_total",
                "median_saving_m2",
                "n_identified_positive",
            ]:
                row["matched_" + k] = control[k]
                row["change_" + k] = subtract(comp[k], control[k])
            for k, v in control.items():
                if k.startswith(("S0_", "S2_", "delta_")):
                    row["matched_" + k] = v
            row.update({"change_delta_" + k: v for k, v in change.items()})
            rows.append(row)
    z = pd.DataFrame(rows).sort_values(["condition_id", "household"])
    assert len(z) == 60 and (z.groupby("condition_id").n.sum() == 200).all()
    # Check archived estimates that do not involve logistic regression.
    old = pd.read_csv(R / "ablations/summary.csv", dtype={"value": str})
    v = z.merge(
        old,
        on=["ablation", "value", "sample", "household"],
        validate="1:1",
        suffixes=("", "_old"),
    )
    assert len(v) == len(z)
    for k in [
        "adequate_S0",
        "adequate_S2",
        "mean_fci_S2",
        "mean_form_effect",
        "mean_time_effect",
        "median_saving_m2",
        "n_identified_positive",
        "change_median_saving_m2",
    ]:
        np.testing.assert_allclose(
            v[k], v[k + "_old"], rtol=0, atol=1e-7, equal_nan=True
        )
    np.testing.assert_allclose(
        v.change_mean_fci_S2, v.paired_mean_fci_S2_change, rtol=0, atol=1e-7
    )
    z.to_csv(OUT / "sensitivity_arms.csv", index=False)
    print(
        "Mean and adequacy contrasts:",
        len(z),
        "paired crossing points:",
        z.change_delta_supported.sum(),
        "with interval:",
        z.change_delta_lo.notna().sum(),
    )
    return z


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sol = pd.read_csv(R / "expA_f1/solutions.csv", low_memory=False)
    benchmark(sol)
    sensitivity(sol)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if not a.dry_run:
        main()
