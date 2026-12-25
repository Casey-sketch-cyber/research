"""Run the revision statistics against frozen validator results."""

import argparse, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import isotonic_regression, least_squares
from scipy.stats import ks_2samp, spearmanr
from tqdm import tqdm
import yaml


def firth(x, y):
    """Jeffreys adjusted logistic scores. Return coefficients on original scale."""
    x = np.asarray(x, float)
    X = np.column_stack([np.ones(len(x)), (x - x.mean()) / x.std()])
    b = np.zeros(2)
    for _ in range(300):
        p = expit(X @ b)
        w = p * (1 - p)
        inv = np.linalg.inv((X.T * w) @ X)
        hat = w * ((X @ inv) * X).sum(1)
        step = inv @ X.T @ (y - p + hat * (0.5 - p))
        b += step / max(1, np.abs(step).max() / 2)
        if abs(step).max() < 1e-8:
            return b[0] - b[1] * x.mean() / x.std(), b[1] / x.std()
    return np.nan, np.nan


ISO_TOL = 1e-12


def isotonic_inverse(x, v, t):
    """Read the first crossing, treating rounding in a pooled level as a tie."""
    j = np.minimum(np.searchsorted(v, t - ISO_TOL), len(v) - 1)
    out = x[j].astype(float, copy=True)
    # Below support, at a plateau or above support the clamped result is a knot.
    interior = (j > 0) & (v[j] > t + ISO_TOL)
    k = j[interior]
    portion = (t[interior] - v[k - 1]) / (v[k] - v[k - 1])
    out[interior] = x[k - 1] + portion * (x[k] - x[k - 1])
    return out


def curve(a, w=2, method="max"):
    """Compute identified positive gains and support-clipped lower bounds."""
    area, y, z = a.T
    bins = np.minimum((area - 8) // w, np.ceil(42 / w) - 1)
    u, n = np.unique(bins, return_counts=True)
    x = 8 + w * u + np.minimum(w, 42 - w * u) / 2
    m = np.array([np.median(y[bins == i]) for i in u])
    if method == "max":
        v = np.maximum.accumulate(m)
    elif method == "logit":
        fit = least_squares(
            lambda b: np.sqrt(n) * (expit(b[0] + x * b[1]) - m),
            [-1, 0.1],
            bounds=([-100, 0], [100, 10]),
            max_nfev=5000,
        )
        assert fit.success
        v = expit(fit.x[0] + x * fit.x[1])
    else:
        v = isotonic_regression(m, weights=n).x
        if method == "smooth":
            v = np.convolve(np.pad(v, 1, mode="edge"), np.ones(3) / 3, "valid")
        lo = isotonic_inverse(x, v, y)
        hi = isotonic_inverse(x, v, z)
        g = np.maximum(0, hi - lo)
        supported = (z > y) & (y > v[0] + ISO_TOL) & (z <= v[-1] + ISO_TOL)
        return g[supported], g

    def inv(t):
        j = np.searchsorted(v, t).clip(1, len(v) - 1)
        return np.where(
            t <= v[0],
            x[0],
            np.where(
                t > v[-1],
                x[-1],
                x[j - 1]
                + (t - v[j - 1])
                * (x[j] - x[j - 1])
                / np.maximum(1e-15, v[j] - v[j - 1]),
            ),
        )

    g = np.maximum(0, inv(z) - inv(y))
    return g[(z > y) & (y > v[0]) & (z <= v[-1])], g


def _ci(x):
    return np.nanpercentile(x, [2.5, 97.5]) if np.isfinite(x).any() else [np.nan] * 2


def _run(config):
    rng = np.random.default_rng(yaml.safe_load(config.read_text())["seed"])
    digest = hashlib.sha256(
        config.read_bytes() + Path(__file__).read_bytes()
    ).hexdigest()
    root = Path("results/r1")
    root.mkdir(exist_ok=True)

    def save(name, data, cols=None):
        frame = pd.DataFrame(data, columns=cols.split() if cols else None)
        frame["config_hash"] = digest
        frame.to_csv(root / (name + ".csv"), index=False)

    x = pd.read_csv("results/expA_f1/solutions.csv", float_precision="round_trip")
    assert x.validator_pass.all()
    c = pd.read_csv("results/corpus/corpus_units.csv", low_memory=False)
    q = (
        x.pivot(
            index=["unit_key", "household", "source", "nia_m2"],
            columns="strategy",
            values="fci_validator",
        )
        .reset_index()
        .merge(c[["unit_key", "group_id"]], validate="m:1")
    )
    assert len(q) * 3 == len(x) and q[["S0", "S1", "S2"]].notna().all().all()
    q["h"] = q.household.str[:2]
    q["pop"] = np.where(q.source == "D3", "shell", "observed")
    q["band"] = pd.cut(
        q.nia_m2.round(6), [8, 20, 30, 40, 51], labels=[8, 20, 30, 40], right=False
    )
    q["bin"] = ((q.nia_m2.round(6) - 8) // 2) * 2 + 8
    q["gain"] = q.S2 - q.S0
    q["tb"] = (
        x[x.strategy == "S2"]
        .set_index(["unit_key", "household"])
        .tb.reindex(pd.MultiIndex.from_frame(q[["unit_key", "household"]]))
        .values
    )
    save(
        "bands",
        q.groupby(["pop", "band", "h"], observed=True)
        .agg(
            n=("S0", "size"),
            static=("S0", "mean"),
            delta=("gain", "mean"),
            burden=("tb", "mean"),
        )
        .reset_index(),
    )
    save(
        "overlap",
        [
            (
                h,
                b,
                s,
                len(o),
                len(g),
                o[s].median(),
                g[s].median(),
                ks_2samp(o[s], g[s]).statistic,
            )
            for (h, b), t in q.groupby(["h", "bin"])
            for o, g in [(t[t.source != "D3"], t[t.source == "D3"])]
            if len(o) * len(g)
            for s in ["S0", "S2"]
        ],
        "h bin strategy observed shells median_obs median_shell ks",
    )
    c = c[c.include & (c.source != "D3")].copy()
    c["sample"] = np.where(
        ~c.in_expA_sample,
        "unselected",
        np.where(c.unit_key.isin(q.unit_key), "retained", "excluded"),
    )
    c["studio_proxy"] = c.n_rooms == 1
    save(
        "selection",
        pd.concat([c, c[c.in_expA_sample].assign(sample="selected")])
        .groupby(["source", "sample"])
        .agg(
            n=("nia_m2", "size"),
            median_area=("nia_m2", "median"),
            rooms=("n_rooms", "mean"),
            one_room=("studio_proxy", "mean"),
            kitchen_dining=("has_kitchen_dining", "mean"),
        )
        .reset_index(),
    )
    obs = q[q.source != "D3"]
    save(
        "exclusion",
        [
            (
                h,
                s,
                len(g),
                c.in_expA_sample.sum(),
                (g[s] >= 0.95).mean(),
                (g[s] >= 0.95).sum() / c.in_expA_sample.sum(),
            )
            for h, g in obs.groupby("h")
            for s in ["S0", "S1", "S2"]
        ],
        "h strategy retained selected adequate lower",
    )
    ab = pd.read_csv("results/ablations/cases.csv")
    save(
        "older",
        ab[ab.household.str.startswith("H5")]
        .groupby(["ablation", "strategy"])
        .agg(
            n=("tb", "size"),
            passed=("validator_pass", "sum"),
            fci=("fci_validator", "mean"),
            tb=("tb", "mean"),
        )
        .reset_index(),
    )
    cross = []
    agree = []
    effects = []
    curves = []
    boots = []
    for pop, t in [("observed", obs), ("pooled", q), *q.groupby("source")]:
        for h, g in t.groupby("h"):
            area = g.nia_m2.to_numpy()
            for tau in [0.90, 0.95, 1.0]:
                values = {}
                for s in ["S0", "S1", "S2"]:
                    y = (g[s].values >= tau).astype(float)
                    a, b = firth(area, y)
                    v = -a / b if b > 0 else np.nan
                    values[s] = (
                        v
                        if area.min() <= v <= area.max() and y.min() != y.max()
                        else np.nan
                    )
                    cutoff = 30 if h in ["H1", "H2"] else 45
                    if area.min() < cutoff <= area.max():
                        agree.append(
                            [
                                pop,
                                h,
                                s,
                                tau,
                                cutoff,
                                len(y),
                                np.mean((area >= cutoff) == y),
                                np.mean((area < cutoff) & (y == 1)),
                                np.mean((area >= cutoff) & (y == 0)),
                            ]
                        )
                for l, r in [("S0", "S2"), ("S0", "S1"), ("S1", "S2")]:
                    cross.append(
                        [
                            pop,
                            h,
                            tau,
                            l,
                            r,
                            values[l],
                            values[r],
                            values[l] - values[r],
                            np.isfinite(values[l] + values[r]),
                        ]
                    )
    save("crossings", cross, "pop h tau left right a_left a_right difference supported")
    save(
        "agreement",
        agree,
        "pop h strategy tau cutoff n agreement below_and_adequate above_and_inadequate",
    )
    for h, g in tqdm(obs.groupby("h")):
        a = g[["nia_m2", "S0", "S2"]].to_numpy()
        for method in ["max", "pava", "smooth", "logit"]:
            for w in range(1, 5):
                i, lo = curve(a, w, method)
                curves.append(
                    [
                        h,
                        method,
                        w,
                        len(i),
                        len(i) / len(g),
                        np.median(i) if len(i) else np.nan,
                        np.median(lo),
                        lo.mean(),
                    ]
                )
        fixed = curve(a)[0]
        res = []
        for _ in range(1000):
            i = curve(a[rng.integers(len(a), size=len(a))])[0]
            res.append(
                [
                    len(i) / len(a),
                    np.median(i) if len(i) else np.nan,
                    np.median(rng.choice(fixed, len(fixed))) if len(fixed) else np.nan,
                ]
            )
        for k, v in zip(["share", "refit", "fixed"], np.array(res).T):
            boots.append([h, k, np.isfinite(v).sum(), *_ci(v)])
        for mode in ["site", "dwelling"]:
            num = np.zeros((2000, 3))
            den = np.zeros(2000)
            for src, t in g.groupby("source"):
                key = "group_id" if mode == "site" and src == "D1" else "unit_key"
                agg = (
                    t.assign(form=t.S1 - t.S0, time=t.S2 - t.S1)
                    .groupby(key)
                    .agg({"gain": "sum", "form": "sum", "time": "sum", "S0": "size"})
                    .values
                )
                draw = agg[rng.integers(len(agg), size=(2000, len(agg)))].sum(1)
                num += draw[:, :3]
                den += draw[:, 3]
            for name, d, b in zip(
                ["total", "form", "time"],
                [g.gain, g.S1 - g.S0, g.S2 - g.S1],
                (num / den[:, None]).T,
            ):
                effects.append(
                    [
                        h,
                        mode,
                        name,
                        d.mean(),
                        *_ci(b),
                        (1 + (abs(b - d.mean()) >= abs(d.mean())).sum()) / 2001,
                    ]
                )
    e = pd.DataFrame(effects, columns="h mode contrast mean lo hi p".split())
    for mode, t in e[e.contrast == "total"].groupby("mode"):
        s = t.p.sort_values()
        e.loc[s.index, "holm"] = (s * np.arange(4, 0, -1)).cummax().clip(upper=1)
    save("effects", e)
    save(
        "curves",
        curves,
        "h method width identified share conditional median_lower mean_lower",
    )
    save("bootstrap", boots, "h target valid lo hi")
    ref = pd.read_csv("results/expA_f1/analysis_p1/paired_equivalent_area.csv")
    ref = ref[
        (ref.pooling == "real_plans")
        & (ref.reference_pooling == "real_plans")
        & (ref.method == "median_bin_cummax")
        & ref.identified_positive_area_gain
    ]
    burden = obs.merge(ref[["unit_key", "household", "delta_ea_m2"]])
    save(
        "burden",
        [
            (
                h,
                len(g),
                g.tb.mean(),
                (
                    g.tb.corr(g.delta_ea_m2, method="spearman")
                    if g.tb.nunique() > 1
                    else np.nan
                ),
            )
            for h, g in burden.groupby("h")
        ],
        "h n mean rho",
    )
    hk = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ]
    )
    save(
        "weights",
        [
            (
                h[:2],
                s,
                f,
                len(g),
                (np.clip(g.fci - f * (g.fci - g.fciq), 0, 1) >= 0.95).mean(),
            )
            for (h, s), g in hk.groupby(["household", "strategy"])
            for f in [0, 0.5, 1, 1.5]
        ],
        "h strategy penalty n adequate",
    )
    save(
        "proof_partial",
        x.groupby("strategy")
        .agg(
            n=("status", "size"),
            bound_recorded=("at_proved_bound", "count"),
            primary_bound=("at_proved_bound", "mean"),
            optimal=("status", lambda z: (z == "OPTIMAL").mean()),
        )
        .reset_index(),
    )
    Path("logs").mkdir(exist_ok=True)
    Path("logs/r1_stats.log").write_text(digest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("config/project.yaml"))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        _run(args.config)
