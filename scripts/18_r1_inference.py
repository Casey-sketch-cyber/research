"""Summarize recomputed paired trials without modifying the production corpus."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from tqdm import tqdm
from fea.io import prepare_cli, start_run
from r1_production import seed, new, trial, schedule

out = Path("results/r1")
contrasts = {"form": ("S1", "S0"), "time": ("S2", "S1"), "total": ("S2", "S0")}


def save(name, rows):
    pd.DataFrame(rows).assign(config_hash=digest).to_csv(out / (name + ".csv"), index=False)


def interval(v):
    return np.quantile(v, [0.025, 0.975])


def nested(full, sample, rng, B=2000):
    """Resample units then draw a centered stratum-specific empirical seed residual."""
    n = len(full)
    combined = np.zeros(B)
    shifts = np.zeros(B)
    shift = 0.0
    groups = list(full.groupby("cell"))
    counts = rng.multinomial(n, [len(g) / n for _, g in groups], size=B)
    for i, (cell, g) in enumerate(groups):
        t = sample[sample.cell == cell]
        assert len(t)
        deltas = t.shift4.to_numpy()
        shift += len(g) * deltas.mean() / n
        shifts += len(g) * rng.choice(deltas, size=(B, len(t))).mean(axis=1) / n
        rep = t[["r0", "r1", "r2"]].to_numpy()
        residual = ((rep - rep.mean(axis=1, keepdims=True)) * np.sqrt(1.5)).ravel()
        count = counts[:, i]
        total = int(count.sum())
        draws = rng.choice(g.value.to_numpy(), size=total) + rng.choice(residual, size=total)
        combined += np.diff(np.r_[0, np.cumsum(draws)][np.r_[0, count.cumsum()]]) / n
    lo, hi = interval(combined)
    sl, sh = interval(shifts)
    return dict(
        n=n,
        sampled=len(sample),
        mean=full.value.mean(),
        lo=lo,
        hi=hi,
        shift=shift,
        shift_lo=sl,
        shift_hi=sh,
        interpret=bool((lo > 0 or hi < 0) and abs(full.value.mean()) > max(abs(sl), abs(sh))),
    )


def h2(t, full):
    rng = np.random.default_rng(seed)
    qual = []
    for (s, cap, m), g in t.groupby(["strategy", "cap", "mult"]):
        gaps = g.gap.dropna()
        qual.append(
            dict(
                strategy=s,
                cap=cap,
                mult=m,
                n=len(g),
                optimal=g.status.eq("OPTIMAL").mean(),
                gaps=len(gaps),
                q25=gaps.quantile(0.25),
                median=gaps.median(),
                q75=gaps.quantile(0.75),
                p95=gaps.quantile(0.95),
                maximum=gaps.max(),
            )
        )
    save("h2_quality", qual)
    decisions = []
    sds = []
    agreement = []
    for (pop, h), g in tqdm(full.groupby(["pop", "household"])):
        a = t[(t.household == h) & t.unit_key.isin(g.unit_key)]
        idx = g.set_index("unit_key")
        for s, z in a[(a.seed == seed) & (a.mult == 1)].groupby("strategy"):
            diff = z.score - z.unit_key.map(idx[s])
            agreement.append(
                dict(
                    pop=pop,
                    h=h[:2],
                    strategy=s,
                    n=len(diff),
                    signed=diff.mean(),
                    mae=diff.abs().mean(),
                    exact=(diff.abs() < 1e-8).mean(),
                    max_abs=diff.abs().max(),
                )
            )
        wide = a.pivot(index=["unit_key", "mult", "seed"], columns="strategy", values="score")
        assert not wide.isna().any().any()
        for label, (s, b) in contrasts.items():
            w = (wide[s] - wide[b]).unstack(["mult", "seed"])
            assert w.shape[1] == 5 and not w.isna().any().any()
            rep = w[[(1, seed + i) for i in range(3)]].to_numpy()
            q = pd.DataFrame(rep, index=w.index, columns=["r0", "r1", "r2"])
            q["cell"] = idx.cell
            q["shift4"] = w[4, seed] - w[1, seed]
            q["shift2"] = w[2, seed] - w[1, seed]
            q["sd"] = rep.std(axis=1, ddof=1)
            sds.extend(q.reset_index().assign(h=h[:2], contrast=label).to_dict("records"))
            decisions.append(
                dict(pop=pop, h=h[:2], contrast=label, **nested(g.assign(value=g[s] - g[b]), q, rng))
            )
    save("h2_seed", sds)
    save("h2_agreement", agreement)
    save("h2", decisions)


def c2(t):
    rows = []
    a = t[(t.kind == "C") | ((t.kind == "H") & t.in_c.eq(True) & (t.seed == seed) & (t.mult == 1))]
    for (pop, h), g in a.groupby(["pop", "household"]):
        w = g.pivot(index="unit_key", columns=["scenario", "strategy"], values="score")
        x = w["base"]
        base = schedule(new, h, "base")
        for k, other in trial._variants(base):
            y = x if other == base else w[k]
            assert not y.isna().any().any()
            diff = y.S2 - y.S0
            rows.append(
                dict(
                    pop=pop,
                    h=h[:2],
                    scenario=k,
                    n=len(x),
                    changed=other != base,
                    base=(x.S2 - x.S0).mean(),
                    total=diff.mean(),
                    change=(diff - (x.S2 - x.S0)).mean(),
                    **{s + "_base": (x[s] >= 0.95).mean() for s in x},
                    **{s + "_change": (y[s] >= 0.95).mean() - (x[s] >= 0.95).mean() for s in x},
                )
            )
    save("c2", rows)


def e2(t):
    import matplotlib.pyplot as plt

    matches = []
    summary = []
    for (h, k), g in t.groupby(["household", "unit_key"]):
        hits = g[g.score >= g.target - 1e-9]
        matches.append(
            dict(
                h=h[:2],
                unit_key=k,
                curve=g["index"].iloc[0],
                extra=hits.extra.min(),
                censored=hits.empty,
                trials=len(g),
            )
        )
    save("e2_pairs", matches)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4), sharex=True, sharey=True)
    for ax, (h, g) in zip(axs, pd.DataFrame(matches).groupby("h")):
        z = g.dropna()
        rho = (
            spearmanr(z.curve, z.extra).statistic
            if len(z) >= 3 and min(z.curve.nunique(), z.extra.nunique()) > 1
            else np.nan
        )
        summary.append(dict(h=h, n=len(g), matched=len(z), censored=len(g) - len(z), rho=rho))
        ax.scatter(z.curve, z.extra, alpha=0.65)
        ax.scatter(
            g[g.censored].curve,
            [20] * g.censored.sum(),
            marker="^",
            color="darkorange",
            label="Censored at 20",
        )
        ax.plot([0, 20], [0, 20], "--", color="grey")
        ax.set(title=h, xlabel="Curve index (m²)", ylabel="Static matched increment (m²)")
        ax.legend()
    fig.tight_layout()
    fig.savefig(out / "e2.png", dpi=180)
    save("e2", summary)


def main(root):
    rows = []
    jobs = json.loads((root / "jobs.json").read_text())
    for j in tqdm(jobs):
        d = json.loads((root / "cache" / (str(j["id"]) + ".json")).read_text())
        assert d["job"] == j
        for r in d["rows"]:
            rows.append({**j, **r, "final": r["stage"] == d["rows"][-1]["stage"]})
    t = pd.DataFrame(rows)
    t.to_csv(out / "trials2.csv", index=False)
    t = t[t.final].copy()
    full = (
        pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
        .pivot(
            index=["unit_key", "source", "nia_m2", "household"],
            columns="strategy",
            values="fci_validator",
        )
        .reset_index()
    )
    for a in (full, t):
        a["pop"] = np.where(a.unit_key.str.startswith("D3"), "generated", "observed")
    full["cell"] = (
        full.source
        + "_"
        + pd.cut(full.nia_m2.round(6), [8, 20, 30, 40, 51], labels=[8, 20, 30, 40], right=False).astype(
            str
        )
    )
    h2(t[t.kind == "H"], full)
    c2(t)
    e2(t[t.kind == "E"])
    e = pd.read_csv(out / "exclusion.csv")
    i = t[t.kind == "I"]
    e["recovered"] = len(i.unit_key.unique())
    e["additional_adequate"] = [
        len(i[(i.household.str[:2] == r.h) & (i.strategy == r.strategy) & (i.score >= 0.95)])
        for r in e.itertuples()
    ]
    e["with_repair"] = (np.rint(e.lower * e.selected) + e.additional_adequate) / e.selected
    save("i2", e)


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    a = p.parse_args()
    _, digest, _ = start_run(a, "18_inference")
    if not a.dry_run:
        main(a.root)
