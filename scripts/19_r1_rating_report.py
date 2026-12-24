"""Analyze completed, independently scored layout forms after scores are locked.

Requires a coordinator key and at least two different assessor files. Blanks
are never treated as failures. This module does not produce synthetic ratings.
"""

from __future__ import annotations

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd
from scipy.stats import rankdata

FIELDS = ("schedule_fit", "access_to_services", "access_to_items", "operating_space")
SEED = 20261224


def load_form(path: Path, key: pd.DataFrame) -> pd.DataFrame:
    f = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    missing = set(["case", "critical_slot", "notes", *FIELDS]).difference(f.columns)
    if missing:
        raise ValueError(f"Missing fields: {sorted(missing)}")
    if not f.case.is_unique or set(f.case) != set(key["case"]):
        raise ValueError("Every assigned case must occur exactly once in each form")
    f = f.set_index("case").loc[key["case"]]
    z = pd.DataFrame(index=f.index)
    for k in FIELDS:
        s = f[k].str.strip()
        if not s.isin(["1", "2", "3", "4", "5", "NA"]).all():
            raise ValueError(
                f"Use 1 to 5 or NA in {k}. Blank and unfinished forms are rejected."
            )
        if (s.eq("NA") & f.notes.str.strip().eq("")).any():
            raise ValueError("Describe any reason for an unassessable item in notes")
        z[k] = pd.to_numeric(s.mask(s == "NA"))
    if z.schedule_fit.count() < 2:
        raise ValueError("No assessable schedule comparison")
    return z


def kappa(a, b):
    """Quadratic weighted kappa on the declared five-category response scale."""
    good = np.isfinite(a) & np.isfinite(b)
    a, b = a[good], b[good]
    n = len(a)
    if n < 2:
        return n, np.nan
    obs = np.mean((a - b) ** 2)
    expected = np.var(a) + np.var(b) + (np.mean(a) - np.mean(b)) ** 2
    return n, (1 - obs / expected if expected > 0 else np.nan)


def rho(x, y):
    """Spearman correlation with average ranks. Constant data have no estimate."""
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan
    u, v = rankdata(x), rankdata(y)
    return float(np.corrcoef(u, v)[0, 1])


def association(frame, reps=2000):
    z = frame.dropna(subset=["mean_schedule_fit", "fci"]).reset_index(drop=True)
    x, y = z["fci"].to_numpy(), z.mean_schedule_fit.to_numpy()
    r = rho(x, y)
    rng = np.random.default_rng(SEED)
    # Give repeated cases from one dwelling the same resampling multiplicity.
    clusters = [
        [q.index.to_numpy() for _, q in b.groupby("unit_key", sort=True)]
        for _, b in z.groupby("source", sort=True)
    ]
    vals = []
    if np.isfinite(r):
        for _ in range(reps):
            draws = np.concatenate(
                [
                    pool[j]
                    for pool in clusters
                    for j in rng.integers(len(pool), size=len(pool))
                ]
            )
            vals.append(rho(x[draws], y[draws]))
    keep = np.isfinite(vals)
    lo, hi = (
        np.quantile(np.asarray(vals)[keep], [0.025, 0.975])
        if reps > 0 and keep.sum() >= 0.8 * reps
        else (np.nan, np.nan)
    )
    return dict(
        cases=len(z),
        dwellings=z.unit_key.nunique(),
        omitted=len(frame) - len(z),
        rho=r,
        lower=lo,
        upper=hi,
        requested_draws=reps,
        defined_draws=int(keep.sum()),
        seed=SEED,
    )


def report(keyfile, forms, output):
    if len(forms) < 2 or len(set(p.resolve() for p in forms)) != len(forms):
        raise ValueError("Provide separate completed forms from at least two raters")
    digests = [hashlib.sha256(p.read_bytes()).hexdigest() for p in forms]
    if len(set(digests)) != len(digests):
        raise ValueError(
            "Byte-identical forms detected. Check for duplicate files before analysis."
        )
    key = pd.read_csv(keyfile, dtype={"case": str})
    if len(key) != 96 or not key.case.is_unique or key.unit_key.nunique() != 91:
        raise ValueError("The linkage key must be the full original 96-case allocation")
    if (
        not key.fci.between(0, 1).all()
        or key[["unit_key", "source", "household"]].isna().any().any()
    ):
        raise ValueError("Incomplete linkage key")
    raters = {f"R{i+1:02d}": load_form(p, key) for i, p in enumerate(forms)}
    # Only consensus scores based on the same set of assessors enter the correlation.
    scores = key[["case", "source", "unit_key", "household", "fci"]].copy()
    primary = np.array([x.schedule_fit.to_numpy(dtype=float) for x in raters.values()])
    scores["mean_schedule_fit"] = primary.mean(axis=0)
    if scores.mean_schedule_fit.count() < 3:
        raise ValueError("Fewer than three cases have complete schedule-fit ratings")
    ag = []
    for a, b in combinations(raters, 2):
        for field in FIELDS:
            n, val = kappa(
                raters[a][field].to_numpy(dtype=float),
                raters[b][field].to_numpy(dtype=float),
            )
            ag.append(
                dict(
                    first=a,
                    second=b,
                    dimension=field,
                    n=n,
                    quadratic_weighted_kappa=val,
                )
            )
    correlations = [dict(schedule="all", **association(scores))]
    for h, g in scores.groupby("household"):
        correlations.append(dict(schedule=h, **association(g)))
    output.mkdir(exist_ok=True, parents=True)
    scores.to_csv(output / "Case_means.csv", index=False)
    pd.DataFrame(correlations).to_csv(output / "Rank_correlations.csv", index=False)
    pd.DataFrame(ag).to_csv(output / "Rater_agreement.csv", index=False)
    pd.DataFrame(dict(rater=list(raters), sha256=digests)).to_csv(
        output / "Input_digests.csv", index=False
    )
    print(
        "Completed forms:",
        len(forms),
        "complete cases:",
        scores.mean_schedule_fit.count(),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("key", type=Path)
    p.add_argument("forms", type=Path, nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if not a.dry_run:
        report(a.key, a.forms, a.out)
