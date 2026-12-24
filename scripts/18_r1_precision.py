"""Paired, source-stratified Firth crossing intervals with explicit support counts."""

from itertools import combinations
from importlib import import_module
from pathlib import Path
import os

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
import pandas as pd
from scipy.special import expit
from tqdm import tqdm

from fea.io import prepare_cli, start_run

firth = import_module("17_r1_stats").firth
out = Path("results/r1")


def draws(frame, seed, reps):
    """Unit multiplicities from sampling clusters within sources, paired over arms."""
    rng = np.random.default_rng(seed)
    boot = np.ones((reps + 1, len(frame)), dtype=np.int32)
    for _, block in frame.groupby("source", sort=True):
        codes, group = pd.factorize(block.cluster, sort=True)
        assert min(codes) >= 0
        boot[1:, block.index] = rng.multinomial(
            len(group), [1 / len(group)] * len(group), size=reps
        )[:, codes]
    return boot


def fit_batch(x, y, mult):
    """Compute Firth adjusted scores for grouped identical covariates.

    Columns correspond to unique areas. Multiplicities count resampled units,
    with each replicate's diagonal leverage counted once per observation.
    """
    area, inverse = np.unique(x, return_inverse=True)
    if len(area) == 1:
        return np.full(len(mult), np.nan)
    # Collapse tied covariates, including all template rows at a nominal HK area.
    if len(area) == len(x):
        idx = np.argsort(x)
        total = mult[:, idx].astype(float)
        cases = total * y[idx]
    else:
        total = np.array([np.bincount(inverse, weights=m, minlength=len(area)) for m in mult])
        cases = np.array([np.bincount(inverse, weights=m * y, minlength=len(area)) for m in mult])
    centre, scale = x.mean(), x.std()
    z = (area - centre) / scale
    v = z * z
    result = np.full(len(total), np.nan)
    valid = (cases.sum(1) > 0) & (cases.sum(1) < total.sum(1)) & ((total > 0).sum(1) >= 2)
    for start in range(0, len(total), 64):
        active = np.flatnonzero(valid[start : start + 64]) + start
        a = np.zeros(len(active))
        b = a.copy()
        for _ in range(300):
            if not len(active):
                break
            m = total[active]
            p = expit(a[:, None] + b[:, None] * z)
            w = p * (1 - p)
            info = w * m
            i0 = info.sum(1)
            i1 = info @ z
            i2 = info @ v
            det = i0 * i2 - i1 * i1
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                hat = (i2[:, None] - 2 * i1[:, None] * z + i0[:, None] * v) * info / det[:, None]
                err = cases[active] - m * p + hat * (0.5 - p)
                s0 = err.sum(1)
                s1 = err @ z
                da = (i2 * s0 - i1 * s1) / det
                db = (i0 * s1 - i1 * s0) / det
                size = np.maximum(abs(da), abs(db))
                step = np.maximum(1.0, size / 2.0)
                a += da / step
                b += db / step
                fitted = centre - a / b * scale
            good = (det > 0) & np.isfinite(size)
            done = good & (size < 1e-8)
            if done.any():
                lo = area[np.argmax(m > 0, axis=1)]
                hi = area[-1 - np.argmax(m[:, ::-1] > 0, axis=1)]
                ok = done & (b > 0) & (fitted >= lo) & (fitted <= hi)
                result[active[ok]] = fitted[ok]
            keep = good & ~done
            active, a, b = active[keep], a[keep], b[keep]
    return result


def intervals(v):
    values = v[1:][np.isfinite(v[1:])]
    estimable = np.isfinite(v[0])
    supported = estimable and len(values) >= 0.8 * (len(v) - 1)
    lo, hi = np.quantile(values, [0.025, 0.975]) if supported else (np.nan, np.nan)
    reason = (
        "reported" if supported else "point_unsupported" if not estimable else "few_supported_draws"
    )
    return dict(
        point=v[0],
        supported=estimable,
        draws=len(v) - 1,
        valid=len(values),
        lo=lo,
        hi=hi,
        status=reason,
    )


def pools():
    sol = pd.read_csv(
        "results/expA_f1/solutions.csv", low_memory=False, float_precision="round_trip"
    )
    groups = pd.read_csv("results/corpus/expA_sample.csv").set_index("unit_key").group_id
    p = sol.pivot(
        index=["source", "unit_key", "household", "nia_m2"],
        columns="strategy",
        values="fci_validator",
    ).reset_index()
    p["cluster"] = p.unit_key.map(groups)
    p.loc[p.source == "D2", "cluster"] = p.loc[p.source == "D2", "unit_key"]
    p["area"] = p.nia_m2
    for pop, d in [("observed", p[p.source != "D3"]), ("pooled", p), *p.groupby("source")]:
        for h, g in d.groupby("household"):
            yield pop, h[:2], g.sort_values("unit_key").reset_index(drop=True), ["S0", "S1", "S2"]
    data = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ]
    )
    data["strategy"] = data.strategy.replace({"S2_kit": "S2_catalogue_optimized"})
    for h, g in data.groupby("household"):
        w = g.pivot(index=["unit_key", "area_m2", "shape"], columns="strategy", values="fciq")
        assert not w.isna().any().any()
        cols = sorted(w.columns)
        yield "HK", h[:2], w.reset_index().rename(
            columns={"area_m2": "area", "shape": "cluster"}
        ).assign(source="HK"), cols


def calculate(task):
    pop, h, frame, columns, seed, reps, digest = task
    weights = draws(frame, seed, reps)
    x = frame.area.to_numpy()
    rows = []
    for t in [0.9, 0.95, 1.0]:
        fitted = {}
        base = dict(
            pop=pop,
            h=h,
            tau=t,
            n=len(x),
            groups=frame.groupby(["source", "cluster"]).ngroups,
            config_hash=digest,
        )
        for s in columns:
            y = (frame[s].to_numpy() >= t - 1e-9).astype(float)
            estimates = fit_batch(x, y, weights)
            if y.min() != y.max():
                a, b = firth(x, y)
                m = -a / b if b > 0 else np.nan
                expected = m if x.min() <= m <= x.max() else np.nan
                assert np.isclose(estimates[0], expected, rtol=0, atol=1e-6, equal_nan=True), (
                    pop,
                    h,
                    s,
                    t,
                )
            fitted[s] = estimates
            rows.append(dict(**base, left=s, right="single", rate=y.mean(), **intervals(estimates)))
        for a, b in combinations(columns, 2):
            rows.append(
                dict(**base, left=a, right=b, rate=None, **intervals(fitted[a] - fitted[b]))
            )
    return rows


def main(args, seed, digest):
    from concurrent.futures import ProcessPoolExecutor

    tasks = [(*v, seed, 1000, digest) for v in pools()]
    with ProcessPoolExecutor(max_workers=args.cores) as pool:
        rows = [r for block in tqdm(pool.map(calculate, tasks), total=len(tasks)) for r in block]
    table = pd.DataFrame(rows)
    ref = pd.read_csv(out / "crossings.csv")
    check = ref.merge(table, on=["pop", "h", "tau", "left", "right"], validate="1:1")
    assert len(check) == len(ref)
    np.testing.assert_allclose(check.difference, check.point, atol=1e-6, rtol=0, equal_nan=True)
    table.to_csv(out / "crossings_precision.csv", index=False)
    print(table.groupby(["pop", "status"]).size().to_string())


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("--cores", type=int, default=4)
    args = p.parse_args()
    config, digest, _ = start_run(args, "18_precision")
    if not args.dry_run:
        main(args, config["seed"], digest)
