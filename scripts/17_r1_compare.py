"""Summarise trial sensitivity without treating solver bounds as validator scores."""

from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def _run(root):
    t = pd.read_csv(root / "trials.csv")
    digest = t.config_hash.unique().item()

    def write(name, g):
        g.assign(config_hash=digest).to_csv(root / (name + ".csv"), index=False)

    a = pd.read_csv("results/expA_f1/analysis_p1/paired_equivalent_area.csv")
    a = a[
        a.pooling.isin(["real_plans", "D3"])
        & (a.reference_pooling == a.pooling)
        & (a.method == "median_bin_cummax")
    ]
    keys = ["unit_key", "household"]
    z = t[t.extra == 0].copy()
    z["h"] = z.household.str[:2]
    write(
        "quality",
        z.assign(optimal=z.status == "OPTIMAL")
        .groupby("strategy")
        .agg(
            n=("score", "size"),
            valid=("valid", "sum"),
            optimal=("optimal", "mean"),
            gaps=("gap", "count"),
            median_gap=("gap", "median"),
            max_gap=("gap", "max"),
        )
        .reset_index(),
    )
    pairs = (
        z.pivot(index=keys + ["h", "cap", "seed"], columns="strategy", values="score")
        .reset_index()
        .merge(
            a[keys + ["S0", "S1", "S2", "source"]],
            on=keys,
            suffixes=("", "_prod"),
            validate="m:1",
        )
    )
    assert not pairs.isna().any().any()
    contrasts = []
    for label, r, l in [
        ("total", "S2", "S0"),
        ("form", "S1", "S0"),
        ("time", "S2", "S1"),
    ]:
        for pop, g in pairs.groupby(pairs.source.eq("D3")):
            delta = g[r] - g[l] - g[r + "_prod"] + g[l + "_prod"]
            tmp = (
                g.assign(change=delta)
                .groupby(["h", "seed", "cap"])
                .change.mean()
                .reset_index()
            )
            contrasts.append(
                tmp.assign(contrast=label, pop="shell" if pop else "observed")
            )
    v = pd.concat(contrasts)
    write("configuration", v)
    e = (
        pd.read_csv(root / "effects.csv")
        .query("mode=='site'")
        .merge(
            v[v["pop"] == "observed"]
            .groupby(["h", "contrast"])
            .change.agg(lambda x: x.abs().max())
            .reset_index()
        )
    )
    e["expanded_low"] = e.lo - e.change
    e["expanded_high"] = e.hi + e.change
    e["detectable"] = (e.expanded_low > 0) & (e["mean"] > e.change)
    write("uncertainty", e)
    sched = z[z.night0.notna()] if "night0" in z else z[z["night0.75"].notna()]
    cols = [
        k for k in z if k.startswith(("night", "work", "storage", "guest", "evening"))
    ]
    write(
        "schedules",
        sched.melt(id_vars=["h", "strategy", "score"], value_vars=cols)
        .assign(change=lambda x: x.value - x.score)
        .groupby(["h", "strategy", "variable"])
        .change.agg(["size", "mean", "min", "max"])
        .reset_index(),
    )
    s = t[t.extra > 0].merge(a[keys + ["S2", "delta_ea_m2"]], on=keys, validate="m:1")
    s["match"] = s.extra.where(s.score >= s.S2 - 1e-10)
    m = (
        s.groupby(keys)
        .agg(
            match=("match", "min"),
            curve=("delta_ea_m2", "first"),
            valid=("valid", "sum"),
        )
        .reset_index()
    )
    write("scaling", m)
    matched = m.dropna()
    write(
        "concordance",
        pd.DataFrame(
            [
                dict(
                    n=len(m),
                    matched=len(matched),
                    rho=(
                        matched.match.corr(matched.curve, method="spearman")
                        if len(matched) >= 3
                        and min(matched.match.nunique(), matched.curve.nunique()) > 1
                        else np.nan
                    ),
                )
            ]
        ),
    )
    fig, ax = plt.subplots(figsize=(4, 4))
    for h, g in matched.groupby("household"):
        ax.scatter(
            g.curve, g.match, label=h[:2], marker="o" if h.startswith("H3") else "x"
        )
    ax.plot([0, 20], [0, 20], ":k")
    ax.set(xlabel="Curve index (m²)", ylabel="First grid match (m²)")
    if len(matched):
        ax.legend()
    fig.tight_layout()
    fig.savefig(root / "scaling.png", dpi=300)
    Path("logs/r1_compare.log").write_text(digest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("results/r1"))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        _run(args.config)
