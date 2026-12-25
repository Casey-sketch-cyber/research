"""Numerical supporting tables and an agreement plot for the scheduled searches.

Run after 18_r1_inference.py. All statistics here describe the frozen allocation.
Do not treat failure to find a match as an observed 20 m² increment.
"""

from __future__ import annotations
from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("results/r1")
D = R / "display"
POPS = {"observed": "Observed", "generated": "Generated"}
HOUSEHOLDS = {
    "H1": "Commuter",
    "H2": "Remote worker",
    "H3": "Couple",
    "H4": "Parent and child",
}
EFFECTS = {"total": "Total", "form": "Form", "time": "Time"}
VARIANTS = {
    "night0.75": "Night × 0.75",
    "night1.25": "Night × 1.25",
    "work0": "Work weight 0",
    "work0.3": "Work weight 0.3",
    "work0.6": "Work weight 0.6",
    "work1": "Work weight 1",
    "guest0": "Guest days 0",
    "guest0.143": "Guest days 0.143",
    "guest0.286": "Guest days 0.286",
    "storage0.5": "Storage × 0.5",
    "storage1.5": "Storage × 1.5",
    "evening0": "No evening demand",
}


def fmt(x, n=4):
    if pd.isna(x):
        return "—"
    if abs(x) < 1e-12:
        x = 0.0
    s = f"{x:.{n}f}"
    if x != 0 and float(s) == 0:
        s = f"{x:.2g}"
    return s.replace("-", "−")


def ci(x, a, b, n=4):
    return f"{fmt(x,n)} [{fmt(a,n)}, {fmt(b,n)}]"


def pc(x):
    assert 0 <= x <= 1
    if 0 < x < 0.0005:
        return "<0.1%"
    if 0.9995 <= x < 1:
        return ">99.9%"
    return f"{x:.1%}"


def change(x):
    return f"{100*x:+.1f}".replace("-", "−") if abs(x) > 1e-10 else "0.0"


def table(folder, tag, names, rows, left):
    assert rows and all(len(row) == len(names) for row in rows)
    align = [":---" if i < left else "---:" for i in range(len(names))]
    md = "\n".join(
        "| " + " | ".join(map(str, row)) + " |" for row in [names, align, *rows]
    )
    (folder / ("S" + tag + ".md")).write_text(md + "\n", encoding="utf8")
    print(tag, len(rows))


def read(name):
    return pd.read_csv(R / (name + ".csv"), float_precision="round_trip", low_memory=False)


def contrast_tables(out):
    data = read("h2").set_index(["pop", "h", "contrast"])
    assert len(data) == 24 and data.index.is_unique
    flags = data["interpret"]
    assert flags.dtype == bool
    qualifies = ((data.lo > 0) | (data.hi < 0)) & (
        abs(data["mean"]) > data[["shift_lo", "shift_hi"]].abs().max(axis=1)
    )
    assert (qualifies == flags).all()
    primary = data.cluster_seed_holm.dropna()
    assert len(primary) == 4 and all(
        p == "observed" and z == "total" for p, _, z in primary.index
    )
    summary = []
    variation = []
    for population, group in POPS.items():
        for h, label in HOUSEHOLDS.items():
            for c, which in EFFECTS.items():
                v = data.loc[(population, h, c)]
                decimals = 5 if c == "time" and h in ("H1", "H2") else 4
                assert v.sampled == (200 if population == "observed" else 40)
                assert v.n == (2109 if population == "observed" else 510)
                summary.append(
                    [
                        group,
                        label,
                        which,
                        fmt(v["mean"], decimals),
                        f"[{fmt(v.lo,decimals)}, {fmt(v.hi,decimals)}]",
                        ci(v["shift"], v.shift_lo, v.shift_hi, decimals),
                        f"[{fmt(v.cluster_seed_lo,decimals)}, {fmt(v.cluster_seed_hi,decimals)}]",
                        "Yes" if v.interpret else "No",
                    ]
                )
                variation.append(
                    [
                        group,
                        label,
                        which,
                        int(v.seed_vary),
                        fmt(v.seed_sd_mean),
                        fmt(v.seed_sd_median),
                        fmt(v.seed_sd_q95),
                        fmt(v.mean_shift2),
                        fmt(v.cluster_seed_holm),
                    ]
                )
    table(
        out,
        "M",
        [
            "Sample",
            "Household",
            "Effect",
            "Mean",
            "Unit + seed 95% CI",
            "4× − 1× shift [95% CI]",
            "Cluster + seed 95% CI",
            "Pass",
        ],
        summary,
        3,
    )
    table(
        out,
        "N",
        [
            "Sample",
            "Household",
            "Effect",
            "Varying pairs",
            "Mean SD",
            "Median SD",
            "95th percentile SD",
            "2× − 1× shift",
            "Holm P",
        ],
        variation,
        3,
    )
    q = read("h2_quality").sort_values(["workers", "mult", "strategy"])
    assert len(q) == 18 and q.n.sum() == 14400 and q.n.eq(q.valid).all()
    qual = []
    for v in q.itertuples():
        assert v.cap == v.mult * (120 if v.workers == 4 else 30)
        qual.append(
            [
                v.strategy,
                f"{v.mult}×",
                int(v.cap),
                int(v.workers),
                f"{v.n:,}",
                pc(v.optimal),
                pc(v.primary_bound),
                f"{v.gaps:,}",
                (f"{fmt(v.median,3)} [{fmt(v.q25,3)}, {fmt(v.q75,3)}]" if v.gaps else "—"),
                fmt(v.p95, 3),
            ]
        )
    table(
        out,
        "O",
        [
            "Strategy",
            "Budget",
            "Cap (s)",
            "Workers",
            "Runs",
            "Optimal status",
            "At capacity bound, TB = 0",
            "With gap",
            "Median gap [Q1, Q3]",
            "95th percentile gap",
        ],
        qual,
        1,
    )
    z = read("h2_agreement").sort_values(
        ["pop", "h", "strategy"], ascending=[False, True, True]
    )
    assert len(z) == 24 and z.n.sum() == 2880
    agree = [
        [
            POPS[v.pop],
            HOUSEHOLDS[v.h],
            v.strategy,
            v.n,
            pc(v.exact),
            fmt(v.signed),
            fmt(v.mae),
            fmt(v.max_abs),
        ]
        for v in z.itertuples()
    ]
    table(
        out,
        "P",
        [
            "Sample",
            "Household",
            "Strategy",
            "Pairs",
            "Same FCI",
            "Signed mean difference",
            "Mean absolute difference",
            "Maximum absolute difference",
        ],
        agree,
        3,
    )


def schedules(out):
    results = read("c2")
    assert len(results) == 96 and results.changed.sum() == 50
    assert len(results.query("changed and pop=='observed'")) == 25
    assert not results.duplicated(["pop", "h", "scenario"]).any()
    assert set(results.scenario) == set(VARIANTS)
    checks = ["base", "S0_base", "S1_base", "S2_base"]
    assert results.groupby(["pop", "h"])[checks].nunique().eq(1).all().all()
    for name in ["S0", "S1", "S2"]:
        np.testing.assert_allclose(
            results[name + "_rate"] - results[name + "_base"],
            results[name + "_change"],
            atol=1e-9,
        )
    np.testing.assert_allclose(results.total - results.base, results.change, atol=1e-9)
    assert (
        results.loc[~results.changed, ["S0_change", "S1_change", "S2_change", "change"]]
        .abs()
        .max()
        .max()
        < 1e-9
    )
    assert results.loc[results.changed, "n"].sum() == 2500
    rows = []
    for pop, pname in POPS.items():
        for h, hname in HOUSEHOLDS.items():
            g = results[results["pop"].eq(pop) & results.h.eq(h)]
            first = g.iloc[0]
            rows.append(
                [
                    pname,
                    hname,
                    "Reference",
                    fmt(first.base),
                    "—",
                    *[pc(first[s + "_base"]) for s in ("S0", "S1", "S2")],
                ]
            )
            for v in g[g.changed].itertuples():
                rows.append(
                    [
                        pname,
                        hname,
                        VARIANTS[v.scenario],
                        fmt(v.total),
                        fmt(v.change),
                        change(v.S0_change),
                        change(v.S1_change),
                        change(v.S2_change),
                    ]
                )
    table(
        out,
        "Q",
        [
            "Sample",
            "Household",
            "Schedule",
            "S2 − S0",
            "Change in S2 − S0",
            "S0",
            "S1",
            "S2",
        ],
        rows,
        3,
    )


def match_table(out):
    x = read("e2")
    assert len(x) == 2 and x.n.eq(60).all() and x.n.eq(x.matched + x.censored).all()
    table(
        out,
        "R",
        [
            "Household",
            "Matched",
            "No match",
            "Spearman ρ",
            "Median index (m²)",
            "Median increment (m²)",
            "Median difference (m²)",
            "Mean absolute error (m²)",
            "Within 2 m²",
        ],
        [
            [
                HOUSEHOLDS[v.h],
                v.matched,
                v.censored,
                fmt(v.rho, 3),
                fmt(v.median_curve, 2),
                fmt(v.median_static, 2),
                fmt(v.median_signed, 2),
                fmt(v.mae, 2),
                v.within_2m2,
            ]
            for v in x.itertuples()
        ],
        1,
    )


def recovered(out):
    inp = pd.read_csv(R / "trials2.csv.gz", low_memory=False, float_precision="round_trip")
    x = inp[inp.kind.eq("I") & inp.final].copy()
    x["h"] = x.household.str[:2]
    k = set(read("repair").query("recovered").unit_key)
    assert set(x.unit_key) == k and len(k) == 5 and len(x) == 60
    q = read("i2")
    rows = []
    contributions = []
    for v in q.itertuples():
        g = x[x.h.eq(v.h) & x.strategy.eq(v.strategy)]
        assert len(g) == v.recovered == len(k) and set(g.unit_key) == k
        assert int(g.score.ge(0.95).sum()) == v.additional_adequate
        n = int(np.rint(v.adequate * v.retained)) + int(v.additional_adequate)
        assert np.isclose(n / v.selected, v.with_repair)
        screened = n / (v.retained + v.recovered)
        contributions.append(
            dict(
                h=v.h,
                strategy=v.strategy,
                n_recovered=len(g),
                mean_fci=g.score.mean(),
                added_adequate=v.additional_adequate,
                n_evaluable=v.retained + v.recovered,
                adequate_evaluable=screened,
                n_selected=v.selected,
                lower_with_repair=v.with_repair,
            )
        )
        rows.append(
            [
                HOUSEHOLDS[v.h],
                v.strategy,
                fmt(g.score.mean(), 3),
                v.additional_adequate,
                pc(v.adequate),
                pc(screened),
                pc(v.lower),
                pc(v.with_repair),
            ]
        )
    pd.DataFrame(contributions).to_csv(D / "entrance_recovery.csv", index=False)
    table(
        out,
        "S",
        [
            "Household",
            "Strategy",
            "Mean FCI of 5",
            "Adequate of 5",
            "Retained (2,109)",
            "With repair (2,114)",
            "All fail (2,232)",
            "With repair (2,232)",
        ],
        rows,
        2,
    )


def agreement_plot(out):
    """Separate the unobserved endpoints physically from observed matches."""
    pl = import_module("19_r1_plates")
    pl.d.style()
    x = read("e2_pairs")
    r = read("e2").set_index("h")
    assert len(x) == 120 and not x.duplicated(["h", "unit_key"]).any()
    assert x.censored.equals(x.extra.isna()) and x.curve.gt(0).all()
    assert set(x.h) == {"H3", "H4"} and r.index.is_unique
    assert x.loc[~x.censored, "extra"].between(0.25, 20).all()
    out.mkdir(parents=True, exist_ok=True)
    x.drop(columns=["config_hash"], errors="ignore").to_csv(
        out / "S8_points.csv", index=False
    )
    xmax = max(22, int(np.ceil(x.curve.max())) + 1)
    fig = pl.plt.figure(figsize=(7, 5.12))
    label = pl.d.label
    for j, h in enumerate(["H3", "H4"]):
        g = x[x.h == h]
        v = r.loc[h]
        assert len(g) == 60 and v.censored == g.censored.sum()
        left = 0.085 + 0.478 * j
        label(fig, left - 0.064, 0.974, chr(65 + j), 10.7, True, color=pl.BLUE)
        label(fig, left, 0.974, HOUSEHOLDS[h], 10.7)
        label(
            fig,
            left,
            0.923,
            f"{int(v.matched)} matched   ·   {int(v.censored)} without a match",
            9.1,
            False,
        )
        panel = fig.add_axes((left, 0.263, 0.403, 0.535))
        strip = fig.add_axes((left, 0.825, 0.403, 0.054))
        panel.set_xlim(-0.75, xmax)
        panel.set_ylim(-0.75, 20.75)
        panel.set_xticks([0, 5, 10, 15, 20])
        panel.set_yticks([0, 5, 10, 15, 20])
        panel.set_ylabel("Static area increment (m²)" if j == 0 else "", fontsize=9)
        panel.set_xlabel("Curve-referenced gain (m²)", fontsize=9, labelpad=5)
        panel.tick_params(length=2.5, pad=3)
        panel.grid(True, color=pl.GRID, lw=0.5)
        panel.plot([0, 20], [0, 20], ls=(0, (4, 3)), color=pl.MUTED, lw=1.1, zorder=2)
        hits = g[~g.censored].groupby(["curve", "extra"]).size().rename("k").reset_index()
        panel.scatter(
            hits.curve,
            hits.extra,
            s=22 * hits.k,
            color=pl.BLUE,
            alpha=0.72,
            edgecolor="white",
            linewidth=0.48,
            zorder=4,
        )
        misses = g[g.censored].groupby("curve").size().rename("k").reset_index()
        strip.set_facecolor("#F7EFE8")
        strip.scatter(
            misses.curve,
            np.zeros(len(misses)),
            marker="^",
            s=27 * misses.k,
            color=pl.RED,
            linewidth=0.45,
            edgecolor="white",
            alpha=0.88,
        )
        strip.set_xlim(panel.get_xlim())
        strip.set_ylim(-1, 1)
        strip.set_xticks([])
        strip.set_yticks([])
        for side in strip.spines.values():
            side.set_visible(False)
        if not len(misses):
            strip.text(
                0.5,
                0.5,
                "No censored cases",
                transform=strip.transAxes,
                fontsize=8.2,
                color=pl.MUTED,
                ha="center",
                va="center",
            )
        label(
            fig,
            left + 0.201,
            0.124,
            f"Spearman ρ = {fmt(v.rho,2)}    ·    MAE = {fmt(v.mae,2)} m²",
            9,
            True,
            align="center",
        )
    keys = [
        pl.Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            ms=5.4,
            color=pl.BLUE,
            label="Match found",
        ),
        pl.Line2D(
            [0],
            [0],
            marker="^",
            linestyle="none",
            ms=5.4,
            color=pl.RED,
            label="No match through +20 m² (upper strip)",
        ),
        pl.Line2D([0], [0], lw=1.1, ls=(0, (4, 3)), color=pl.MUTED, label="Equal values"),
    ]
    fig.legend(
        handles=keys,
        ncols=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.01),
        columnspacing=1.5,
        handlelength=1.65,
        fontsize=8.5,
    )
    pl.save(fig, out, "S8")


def run(tables, art=None):
    tables.mkdir(parents=True, exist_ok=True)
    contrast_tables(tables)
    schedules(tables)
    match_table(tables)
    recovered(tables)
    if art is not None:
        agreement_plot(art)


if __name__ == "__main__":
    from r1_release_run import options

    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--art", type=Path)
    p.add_argument("--dry-run", action="store_true")
    a = options(p, "21_r1_timed")
    if not a.dry_run:
        run(a.out, a.art)
