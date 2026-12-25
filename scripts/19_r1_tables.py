"""Rebuild numerical Markdown tables from the paired rows and analysis ledgers.

Run 19_r1_summaries.py before this script. Each table is plain UTF-8 and is
checked against the manuscript independently of the Word layout pass.
"""

from pathlib import Path
import argparse
import numpy as np
import pandas as pd


def build(d: Path, out: Path, include_trials: bool) -> None:
    """Write the result tables and supplementary comparisons."""
    out.mkdir(exist_ok=True, parents=True)
    N = {
        "H1": "Single commuter",
        "H2": "Single remote worker",
        "H3": "Couple",
        "H4": "Parent and child",
    }
    B = {8: "below 20 m²", 20: "20–30 m²", 30: "30–40 m²", 40: "40–50 m²"}
    P = {
        "observed": "Observed plans",
        "D3": "Generated shells (D3)",
        "D1": "Swiss Dwellings (D1)",
        "D2": "ResPlan (D2)",
        "pooled": "Pooled (D1 + D2 + D3)",
    }
    f = lambda v, k=3: "—" if pd.isna(v) else f"{v:.{k}f}".replace("-", "−")
    ci = lambda m, a, b, k=3: f"{f(m,k)} [{f(a,k)}, {f(b,k)}]"
    pc = lambda v: f"{100*v:.1f}%"

    def md(head, align, rows, name):
        t = ["| " + " | ".join(head) + " |", "| " + " | ".join(align) + " |"] + [
            "| " + " | ".join(map(str, r)) + " |" for r in rows
        ]
        (out / f"{name}.md").write_text("\n".join(t) + "\n", encoding="utf-8")

    # band tables
    b = pd.read_csv(d / "bands_ci.csv")
    head = [
        "Sample and NIA band",
        "Household",
        "Pairs",
        "Mean static FCI",
        "Total effect S2 − S0 [95% CI]",
        "Adequate S0",
        "Adequate S2",
        "Mean TB (S2)",
    ]
    al = [":---", ":---", "---:", "---:", ":---", "---:", "---:", "---:"]

    def bandrows(q):
        r = []
        for x in q.itertuples():
            lab = ("Observed, " if x.pop == "observed" else "Generated, ") + B[x.band]
            r.append(
                [
                    lab,
                    N[x.h],
                    f"{x.n:,}",
                    f(x.s0_mean),
                    ci(x.gain, x.lo, x.hi),
                    pc(x.adequate_s0),
                    pc(x.adequate_s2),
                    f(x.tb_mean, 2),
                ]
            )
        return r

    md(
        head,
        al,
        bandrows(
            pd.concat(
                [b[b["pop"] == "observed"], b[(b["pop"] == "shell") & (b.band == 8)]]
            )
        ),
        "T6",
    )
    md(head, al, bandrows(b[(b["pop"] == "shell") & (b.band > 8)]), "SA")

    # effects
    t = pd.read_csv(d / "totals.csv").set_index(["pop", "h", "contrast"])
    e = pd.read_csv("results/r1/effects.csv")
    s = e[e["mode"].eq("site")].set_index(["h", "contrast"])
    x = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    x["h"] = x.household.str[:2]
    p = x.pivot(
        index=["unit_key", "h", "source"], columns="strategy", values="fci_validator"
    ).reset_index()
    src = {
        "observed": ["D1", "D2"],
        "D3": ["D3"],
        "D1": ["D1"],
        "D2": ["D2"],
        "pooled": ["D1", "D2", "D3"],
    }
    gate = None
    if include_trials:
        timed = pd.read_csv("results/r1/h2.csv").set_index(["pop", "h", "contrast"])
        gate = timed.interpret
        assert len(gate) == 24 and gate.dtype == bool

    def decision(pop, h):
        key = "observed" if pop == "observed" else "generated"
        selected = [k for k in ("total", "form", "time") if gate.loc[(key, h, k)]]
        return ", ".join(selected).capitalize() if selected else "None"

    def effrows(pops, include):
        r = []
        for q in pops:
            for h in N:
                g = p[p.source.isin(src[q]) & p.h.eq(h)]
                c = []
                for k in ("total", "form", "time"):
                    v = s.loc[(h, k)] if q == "observed" else t.loc[(q, h, k)]
                    # Report the paired, cluster-plus-seed intervals alongside the
                    # corresponding primary tests. The decision still uses the
                    # original unit-plus-seed interval and the 4× shift (Table M).
                    if include:
                        region = "observed" if q == "observed" else "generated"
                        z = timed.loc[(region, h, k)]
                        assert abs(z["mean"] - v["mean"]) < 1e-9
                        bounds = (z.cluster_seed_lo, z.cluster_seed_hi)
                    else:
                        bounds = (v.lo, v.hi)
                    precision = 5 if k == "time" and h in ("H1", "H2") else 4
                    c.append(ci(v["mean"], *bounds, precision))
                r.append(
                    [
                        P[q],
                        N[h],
                        f"{len(g):,}",
                        pc((g.S0 >= 1 - 1e-9).mean()),
                        pc((g.S2 > g.S0 + 1e-9).mean()),
                        *c,
                    ]
                    + ([decision(q, h)] if include else [])
                )
        return r

    head = [
        "Sample",
        "Household",
        "Pairs",
        "Full capacity, S0",
        "Improved, S2 > S0",
        "Total effect S2 − S0",
        "Form effect S1 − S0",
        "Time effect S2 − S1",
    ]
    al = [":---", ":---", "---:", "---:", "---:", ":---", ":---", ":---"]
    md(
        head + (["Passes search criterion"] if include_trials else []),
        al + ([":---"] if include_trials else []),
        effrows(["observed", "D3"], include_trials),
        "T7",
    )
    md(head, al, effrows(["D1", "D2", "pooled"], False), "SB")

    # Area
    a = pd.read_csv(d / "area_intervals.csv").set_index(["pop", "h"])

    def arearows(pops):
        rows = []
        for name, key in pops:
            for h in N:
                z = a.loc[(key, h)]
                med = "—"
                fixed = "—"
                if z.identified:
                    med = (
                        ci(z["median"], z.refit_lo, z.refit_hi, 2)
                        if pd.notna(z.refit_lo)
                        else f(z["median"], 2) + " (CI not supported)"
                    )
                    fixed = f"[{f(z.fixed_lo,2)}, {f(z.fixed_hi,2)}]"
                rows.append(
                    [
                        name,
                        N[h],
                        f"{int(z.identified):,} ({pc(z.share)})",
                        med,
                        fixed,
                        f(z.median_lower, 2),
                        f(z.mean_lower, 2),
                    ]
                )
        return rows

    head = [
        "Sample",
        "Household",
        "Pairs with identified positive gain",
        "Conditional median ΔEA, m² [95% CI]",
        "95% CI, identified set held fixed",
        "Median ΔEA, all pairs (lower bound, m²)",
        "Mean lower bound, all pairs (m²)",
    ]
    al = [":---", ":---", "---:", ":---", ":---", "---:", "---:"]

    md(
        head,
        al,
        arearows([("Observed plans", "real_plans"), ("Generated shells (D3)", "D3")]),
        "T8",
    )
    md(
        head,
        al,
        arearows([("Swiss Dwellings (D1)", "D1"), ("ResPlan (D2)", "D2")]),
        "SC",
    )
    o = out
    x = pd.read_csv("results/r1/crossings_precision.csv")
    N = dict(
        H1="Single commuter",
        H2="Single remote worker",
        H3="Couple",
        H4="Parent and child",
    )
    LABELS = dict(
        observed="Observed plans", D3="Generated shells", pooled="Pooled sample"
    )

    def cell(p, h, t, l, r="single"):
        v = x[
            (x["pop"] == p)
            & (x.h == h)
            & ((x.tau - t).abs() < 1e-9)
            & (x.left == l)
            & (x.right == r)
        ].iloc[0]
        if not v.supported:
            return "unsupported"
        return f(v.point, 2) + (
            f" [{f(v.lo,2)}, {f(v.hi,2)}]"
            if pd.notna(v.lo)
            else f" (no interval; {int(v.valid)} draws)"
        )

    T = (0.9, 0.95, 1.0)

    def put(n, h, a, rows):
        (o / f"{n}.md").write_text(
            "\n".join("| " + " | ".join(r) + " |" for r in [h, a, *rows]) + "\n",
            encoding="utf-8",
        )

    put(
        "T8b",
        ["Household", *[f"S0 to S2, τ = {t:.2f}" for t in T]],
        [":---"] * 4,
        [[N[h], *[cell("observed", h, t, "S0", "S2") for t in T]] for h in N],
    )
    put(
        "SD",
        [
            "Sample",
            "Household",
            "τ",
            "$A_{\\min}$ S0",
            "$A_{\\min}$ S1",
            "$A_{\\min}$ S2",
            "S0 − S2",
            "S0 − S1",
            "S1 − S2",
        ],
        [":---", ":---", "---:"] + [":---"] * 6,
        [
            [
                LABELS[p],
                N[h],
                f"{t:.2f}",
                *[cell(p, h, t, s) for s in ("S0", "S1", "S2")],
                cell(p, h, t, "S0", "S2"),
                cell(p, h, t, "S0", "S1"),
                cell(p, h, t, "S1", "S2"),
            ]
            for p in LABELS
            for h in N
            for t in T
        ],
    )

    # agreement
    g = pd.read_csv("results/r1/agreement.csv")

    def agr(pop, cut):
        r = []
        for h in N:
            for st in ("S0", "S2"):
                k = g[
                    (g["pop"] == pop)
                    & (g.h == h)
                    & (g.strategy == st)
                    & (g.cutoff == cut[h])
                ].sort_values("tau")
                assert len(k) == 3
                m = k.iloc[1]
                r.append(
                    [
                        N[h],
                        st,
                        cut[h],
                        *[pc(1 - v) for v in k.agreement],
                        pc(m.below_and_adequate),
                        pc(m.above_and_inadequate),
                    ]
                )
        return r

    U = dict(H1=30, H2=30, H3=45, H4=45)
    H = {h: 8 for h in N}
    head = [
        "Household",
        "Strategy",
        "Cutoff (m²)",
        "Differ, τ = 0.90",
        "Differ, τ = 0.95",
        "Differ, τ = 1.00",
        "Below cutoff, layout adequate (τ = 0.95)",
        "At or above cutoff, layout not adequate (τ = 0.95)",
    ]
    al = [":---", ":---"] + ["---:"] * 6

    md(head, al, agr("observed", U), "T9")
    # Check constant area indicators directly on the full cohort. The shorter
    # inferential agreement table intentionally excludes all such comparisons.
    score = pd.read_csv(
        "results/expA_f1/solutions.csv", low_memory=False, float_precision="round_trip"
    )
    rows = []
    for generated, cut in ((False, H), (True, U), (True, H)):
        src = score[score.source.eq("D3") == generated]
        for h in N:
            for st in ("S0", "S2"):
                a = src[(src.strategy == st) & src.household.str.startswith(h)]
                assert len(a) == (510 if generated else 2109)
                ok = a.nia_m2.round(6) >= cut[h]
                rows.append(
                    [
                        "Generated shells" if generated else "Observed plans",
                        cut[h],
                        N[h],
                        st,
                        *[pc((ok != (a.fci_validator >= tau)).mean()) for tau in T],
                        "Yes" if ok.nunique() == 1 else "No",
                    ]
                )
    md(
        [
            "Sample",
            "Cutoff (m²)",
            "Household",
            "Strategy",
            "Differ, τ = 0.90",
            "Differ, τ = 0.95",
            "Differ, τ = 1.00",
            "Uninformative by construction",
        ],
        [":---", "---:", ":---", ":---", "---:", "---:", "---:", ":---"],
        rows,
        "SE",
    )
    z = pd.read_csv(d / "agreement_area_basis.csv")
    md(
        [
            "Household",
            "Strategy",
            "Cutoff used (m²)",
            "Differ, τ = 0.95",
            "Below cutoff, adequate",
            "At or above cutoff, not adequate",
        ],
        [":---", ":---"] + ["---:"] * 4,
        [
            [
                N[v.h],
                v.strategy,
                f"{v.cutoff:g}",
                pc(1 - v.agree),
                pc(v.below_ok),
                pc(v.above_not),
            ]
            for v in z.itertuples()
        ],
        "SF",
    )
    # curves
    k = pd.read_csv("results/r1/curves.csv")
    k = k[k.h.isin(["H2", "H3", "H4"])]
    M = dict(
        max="Cumulative maximum",
        pava="Isotonic",
        smooth="Isotonic, smoothed over three bins",
        logit="Non-decreasing logistic",
    )
    md(
        [
            "Household",
            "Curve",
            "Bin width (m)".replace("(m)", "(m²)"),
            "Identified pairs",
            "Conditional median (m²)",
            "Mean lower bound, all pairs (m²)",
        ],
        [":---", ":---"] + ["---:"] * 4,
        [
            [
                N[v.h],
                M[v.method],
                int(v.width),
                f"{int(v.identified):,}",
                f(v.conditional, 2),
                f(v.mean_lower, 2),
            ]
            for v in k.itertuples()
        ],
        "SG",
    )
    # search quality
    v = pd.read_csv(d / "certified.csv")
    v = v[v.by.isin(["all", "household", "population"])]
    lab = {"observed": "Observed plans", "shell": "Generated shells", **N}
    md(
        [
            "Group",
            "Strategy",
            "Runs",
            "Full capacity (FCI = 1)",
            "At capacity bound with TB = 0",
            "CP-SAT status optimal",
            "Any certificate of maximum capacity",
            "Runs with a recorded gap",
            "Median gap",
            "95th percentile gap",
        ],
        [":---", ":---"] + ["---:"] * 8,
        [
            [
                lab.get(r.group, "All"),
                r.strategy,
                f"{r.n:,}",
                pc(r.full),
                pc(r.at_bound_zero_burden),
                pc(r.cp_sat_optimal),
                pc(r.certified),
                f"{r.gaps:,}",
                f(r.gap_median, 4),
                f(r.gap_p95, 3),
            ]
            for r in v.itertuples()
        ],
        "SH",
    )

    # Compare standard and equal-budget catalogue runs with the two optimized kits.
    r = pd.read_csv("results/r1/m2_ranges.csv")
    r = r[r.family == "draw"].set_index(["h", "strategy"])
    hk = pd.read_csv(d / "hk_strategy.csv").set_index(["h", "strategy"])
    rows = []
    cases = {
        "S2_kit": "Standard catalogue, extra search",
        "S2_compact_kit": "Compact commuter kit",
        "S2_larger_kit": "Larger couple kit",
    }
    for h in ["H1", "H3", "H4"]:
        strategies = ["S0", "S1", "S2"]
        if h != "H4":
            strategies += ["S2_kit", "S2_compact_kit" if h == "H1" else "S2_larger_kit"]
        for st in strategies:
            code = "S2_catalogue_optimized" if st == "S2_kit" else st
            rate = hk.loc[(h, st), "share"]
            base = cell("HK", h, 0.95, code).replace(
                "unsupported", "no crossing up to 20"
            )
            z = r.loc[(h, st)]
            if z.supported == 0:
                sensitivity = "no crossing up to 20"
            elif np.isclose(z.min_crossing, z.max_crossing):
                sensitivity = f(z.min_crossing, 2) + " (unchanged)"
            else:
                sensitivity = f(z.min_crossing, 2) + "–" + f(z.max_crossing, 2)
            rows.append(
                [
                    N[h],
                    code[:2],
                    cases.get(st, "Standard catalogue"),
                    base,
                    pc(rate),
                    sensitivity,
                ]
            )
    md(
        [
            "Household",
            "Strategy",
            "Furniture set",
            r"$A_{\min}$, m² [95% CI]",
            "Adequate units",
            r"$A_{\min}$ range over 100 random weightings (m²)",
        ],
        [":---"] * 4 + ["---:", ":---"],
        rows,
        "T10",
    )

    inj = pd.read_csv("results/r1/mutations.csv")
    kinds = {
        "clearance": "Clearance strip overlapped by another body",
        "overlap": "Two bodies overlap",
        "outside": "Body outside the legal zone",
        "state": "State not defined for the item",
        "path": "Entrance path narrower than 0.60 m",
        "control": "Control path of legal width",
        "unreachable": "Credited item cannot be reached",
    }
    rows = []
    for code, label in kinds.items():
        z = inj[inj["class"] == code]
        sizes = ", ".join(f(v, 2) for v in z.metres.dropna()) or "—"
        rows.append(
            [
                label,
                sizes,
                *[
                    f"{int(z[col].sum())} of {len(z)}"
                    for col in ("detected", "rejected")
                ],
            ]
        )
    md(
        ["Injected change", "Size tested (m)", "Flagged", "Layout rejected"],
        [":---"] * 4,
        rows,
        "SI",
    )

    paired = pd.read_csv(d / "m2_paired.csv").set_index(["contrast", "family"])
    labels = {
        "couple_switching": "Couple: S1 to S2, standard catalogue",
        "couple_kit": "Couple: catalogue with extra search to larger kit",
        "commuter_kit": "Single commuter: catalogue with extra search to compact kit",
        "commuter_total": "Single commuter: S0 to S2",
        "parent_total": "Parent and child: S0 to S2",
    }
    rows = []
    for kind, label in labels.items():
        for method, choice in [
            ("equal", "Equal (1)"),
            ("dim", "One at a time, ±50% (12)"),
            ("draw", "Random (100)"),
        ]:
            z = paired.loc[(kind, method)]
            counts = int(z.supported)
            reduction = " / ".join(
                f(u, 2) for u in (z.area_min, z.area_median, z.area_max)
            )
            delta = " / ".join(f(u * 100, 1) for u in (z.adeq_min, z.adeq_max))
            rows.append([label, choice, counts, reduction, int(z.area_positive), delta])
    md(
        [
            "Contrast",
            "Weightings (number)",
            "With a supported crossing",
            r"Reduction in $A_{\min}$: minimum / median / maximum (m²)",
            "Weightings with a reduction",
            "Change in adequate share: minimum / maximum (percentage points)",
        ],
        [":---", ":---", "---:", ":---", "---:", ":---"],
        rows,
        "SJ",
    )

    # A separate compact table keeps the raw and area-standardized comparisons visible.
    cohort = pd.read_csv("results/r1/bedroom_convergence.csv")
    rows = []
    for q in cohort[cohort.rule.isin(["window", "dimensions"])].itertuples():
        rows.append(
            [
                "Dimensions and window" if q.rule == "window" else "Dimensions only",
                "Within area bands" if q.adjusted else "All",
                q.outcome.replace("S0_sleep", "S0, full night credit"),
                int(q.n_ge2),
                int(q.n_lt2),
                f(q.ge2, 4),
                f(q.lt2, 4),
                ci(q.difference, q.lo, q.hi, 4),
            ]
        )
    md(
        [
            "Criterion",
            "Comparison",
            "Couple outcome",
            "Dwellings, ≥2 bedspaces",
            "Dwellings, <2 bedspaces",
            "Mean, ≥2",
            "Mean, <2",
            "Difference [95% CI]",
        ],
        [":---"] * 3 + ["---:"] * 4 + [":---"],
        rows,
        "SK",
    )
    # Two unnumbered tables in the sampling and screening section.
    sel = pd.read_csv("results/r1/selection.csv")
    assert len(sel) == 7 and sel[["source", "sample"]].drop_duplicates().shape[0] == 7
    md(
        [
            "Source",
            "Plans",
            "n",
            "Median NIA (m²)",
            "Mean habitable rooms",
            "One-room share",
        ],
        [":---", ":---"] + ["---:"] * 4,
        [
            [
                v.source,
                v.sample,
                f"{v.n:,}",
                f(v.median_area, 2),
                f(v.rooms, 2),
                pc(v.one_room),
            ]
            for v in sel.itertuples()
        ],
        "SC2",
    )
    ex = pd.read_csv("results/r1/exclusion.csv")
    assert len(ex) == 12 and ex.retained.eq(2109).all() and ex.selected.eq(2232).all()
    md(
        [
            "Household",
            "Strategy",
            "Adequate, retained plans (n = 2,109)",
            "Adequate if all excluded plans fail (n = 2,232)",
        ],
        [":---", ":---", "---:", "---:"],
        [[N[v.h], v.strategy, pc(v.adequate), pc(v.lower)] for v in ex.itertuples()],
        "SC3",
    )

    # The early budget check predates the production-scale replication.
    stress = pd.read_csv("results/r1/trials.csv")
    stress = stress[stress.extra == 0].copy()
    assert stress.valid.all() and stress.score.between(0, 1 + 1e-9).all()
    dims = ["unit_key", "household", "strategy", "seed", "cap"]
    assert stress[dims].drop_duplicates().shape[0] == len(stress) == 432
    assert stress[dims].nunique().tolist() == [9, 4, 3, 2, 2]
    assert set(stress.cap) == {5, 15}
    data = []
    for (cap, strat), vals in stress.groupby(["cap", "strategy"], sort=True):
        assert len(vals) == 72
        data.append(
            [
                int(cap),
                strat,
                len(vals),
                f(vals.score.mean(), 4),
                int(vals.score.eq(0).sum()),
                int(vals.status.eq("OPTIMAL").sum()),
                int(vals.status.eq("TIMEOUT_WITH_INCUMBENT").sum()),
            ]
        )
    md(
        [
            "Cap (s)",
            "Strategy",
            "Runs",
            "Mean FCI",
            "Zero FCI",
            "Optimal status",
            "Timeout with incumbent",
        ],
        ["---:", ":---"] + ["---:"] * 5,
        data,
        "SL",
    )
    print("Written", len(list(out.glob("*.md"))), "tables to", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derived", type=Path, default=Path("results/r1/display"))
    p.add_argument("--out", type=Path, default=Path("results/r1/tables"))
    p.add_argument(
        "--omit-trials",
        action="store_true",
        help="Omit the decision column if timed trials are not available",
    )
    p.add_argument("--dry-run", action="store_true")
    from r1_release_run import options

    a = options(p, "19_r1_tables")
    if not a.dry_run:
        build(a.derived, a.out, not a.omit_trials)
