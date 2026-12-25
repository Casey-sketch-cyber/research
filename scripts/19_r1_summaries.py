"""Derive display data from the paired scores without changing any original analysis.

The summary scripts combine the four original table reductions, with the Firth
crossings and solver diagnostic denominators audited separately.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from fea.io import prepare_cli, start_run


def descriptive(out: Path, seed: int) -> None:
    """Stratified resampling, empty-plan restrictions and threshold agreement."""
    x = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    x["h"] = x.household.str[:2]
    c = pd.read_csv("results/corpus/corpus_units.csv", low_memory=False)[["unit_key", "group_id"]]
    p = (
        x.pivot(
            index=["unit_key", "h", "source", "nia_m2"], columns="strategy", values="fci_validator"
        )
        .reset_index()
        .merge(c, validate="m:1")
    )
    tb = x[x.strategy == "S2"][["unit_key", "h", "tb"]]
    p = p.merge(tb, validate="1:1")
    assert len(p) == 10476 and p.S2.notna().all()
    p["pop"] = np.where(p.source == "D3", "shell", "observed")
    p["band"] = pd.cut(
        p.nia_m2.round(6), [8, 20, 30, 40, 51], right=False, labels=[8, 20, 30, 40]
    ).astype(int)
    p["gain"] = p.S2 - p.S0
    rng = np.random.default_rng(seed)
    rows = []
    for (pop, band, h), g in p.groupby(["pop", "band", "h"]):
        num = np.zeros(2000)
        den = np.zeros(2000)
        for src, t in g.groupby("source"):
            a = (
                t.groupby("group_id" if src == "D1" else "unit_key")
                .gain.agg(["sum", "size"])
                .to_numpy()
            )
            d = a[rng.integers(len(a), size=(2000, len(a)))].sum(1)
            num += d[:, 0]
            den += d[:, 1]
        lo, hi = np.percentile(num / den, [2.5, 97.5])
        rows.append(
            dict(
                pop=pop,
                band=band,
                h=h,
                n=len(g),
                s0_mean=g.S0.mean(),
                gain=g.gain.mean(),
                lo=lo,
                hi=hi,
                full_s0=(g.S0 >= 1 - 1e-9).mean(),
                adequate_s0=(g.S0 >= 0.95).mean(),
                adequate_s2=(g.S2 >= 0.95).mean(),
                improved=(g.gain > 1e-9).mean(),
                tb_mean=g.tb.mean(),
                tb_positive=(g.tb > 0).mean(),
            )
        )
    pd.DataFrame(rows).to_csv(out / "bands_ci.csv", index=False)
    o = p[p["pop"] == "observed"]
    ag = []
    for h, g in o.groupby("h"):
        base = 30 if h in ("H1", "H2") else 45
        for f in (1, 0.95, 0.9):
            for s in ("S0", "S2"):
                y = g[s] >= 0.95
                z = g.nia_m2 >= base * f
                ag.append(
                    dict(
                        h=h,
                        strategy=s,
                        cutoff=base * f,
                        n=len(g),
                        agree=(y == z).mean(),
                        below_ok=(y & ~z).mean(),
                        above_not=(~y & z).mean(),
                    )
                )
    pd.DataFrame(ag).to_csv(out / "agreement_area_basis.csv", index=False)
    a = pd.read_csv("results/ablations/cases.csv", low_memory=False)
    a["h"] = a.household.str[:2]
    w = a[(a.ablation == "walking_width")]
    v = w.pivot_table(
        index=["unit_key", "h", "strategy"],
        columns=w.value.astype(float),
        values=["fci_validator", "validator_pass"],
        aggfunc="first",
    ).reset_index()
    v.columns = ["unit_key", "h", "strategy", "f6", "f9", "p6", "p9"]
    v = v[v.strategy == "S2"]
    v["d"] = v.f9.astype(float) - v.f6.astype(float)
    v["ok"] = v.p9.astype(bool)
    r = [
        dict(
            h=h,
            n=len(g),
            reachable=g.ok.sum(),
            change_all=g.d.mean(),
            change_reachable=g[g.ok].d.mean(),
        )
        for h, g in v.groupby("h")
    ]
    pd.DataFrame(r).to_csv(out / "walkway.csv", index=False)
    e = a[a.household.str.startswith("H5")]
    k = e[e.strategy == "S2"].set_index("unit_key").validator_pass.astype(bool)
    e = e.assign(ok=e.unit_key.map(k), src=np.where(e.source == "D3", "shell", "observed"))
    pd.concat(
        [
            z.groupby(["src", "strategy"])
            .agg(
                n=("ok", "size"),
                reachable=("ok", "sum"),
                fci=("fci_validator", "mean"),
                adequate=("fci_validator", lambda q: (q >= 0.95).mean()),
            )
            .reset_index()
            .assign(subset=l)
            for l, z in (("all", e), ("reachable", e[e.ok]))
        ]
    ).to_csv(out / "older_by_source.csv", index=False)
    u = o.drop_duplicates("unit_key").nia_m2.round(6)
    pd.DataFrame(
        [
            dict(
                observed=len(u),
                below20=(u < 20).sum(),
                at_least40=(u >= 40).sum(),
                share40=(u >= 40).mean(),
                min=u.min(),
                median=u.median(),
            )
        ]
    ).to_csv(out / "counts.csv", index=False)


def effects(out: Path, seed: int) -> None:
    """Unclustered source-stratified supplementary estimators."""
    x = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    x["h"] = x.household.str[:2]
    p = x.pivot(
        index=["unit_key", "h", "source"], columns="strategy", values="fci_validator"
    ).reset_index()
    rng = np.random.default_rng(seed)
    rows = []
    for pop, src in (
        ("observed", ["D1", "D2"]),
        ("D3", ["D3"]),
        ("D1", ["D1"]),
        ("D2", ["D2"]),
        ("pooled", ["D1", "D2", "D3"]),
    ):
        for h, g in p[p.source.isin(src)].groupby("h"):
            for name, a, b in (("total", "S2", "S0"), ("form", "S1", "S0"), ("time", "S2", "S1")):
                d = (g[a] - g[b]).to_numpy()
                s = sum(
                    d[g.source.eq(k).to_numpy()][
                        rng.integers(g.source.eq(k).sum(), size=(1000, g.source.eq(k).sum()))
                    ].sum(1)
                    for k in src
                ) / len(d)
                rows.append(
                    dict(
                        pop=pop,
                        h=h,
                        contrast=name,
                        n=len(d),
                        mean=d.mean(),
                        lo=np.percentile(s, 2.5),
                        hi=np.percentile(s, 97.5),
                    )
                )
    pd.DataFrame(rows).to_csv(out / "totals.csv", index=False)


def certificates(out: Path) -> None:
    """Separate raw search status, the capacity bound and full service."""
    d = pd.read_csv("results/r1/production_diagnostics.csv.gz")
    x = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)[
        ["unit_key", "household", "strategy", "source", "fci_validator", "tb"]
    ]
    m = d.merge(x, on=["unit_key", "household", "strategy"], validate="1:1")
    assert len(m) == 31428
    m["h"] = m.household.str[:2]
    m["pop"] = m.source.eq("D3").map({True: "shell", False: "observed"})
    m["full"] = m.fci_validator >= 1 - 1e-9
    assert not (m.shared & m.status.eq("OPTIMAL")).any()
    assert (m.fci_validator <= m.primary_upper + 1e-8).all()
    m["certified"] = m.full | m.at_bound | m.status.eq("OPTIMAL")
    rows = []
    for name, keys in (
        ("all", []),
        ("household", ["h"]),
        ("population", ["pop"]),
        ("budget", ["group"]),
        ("pop_household", ["pop", "h"]),
    ):
        for k, g in m.groupby(keys + ["strategy"]):
            k = k if isinstance(k, tuple) else (k,)
            rows.append(
                dict(
                    by=name,
                    group=" ".join(k[:-1]),
                    strategy=k[-1],
                    n=len(g),
                    full=g.full.mean(),
                    at_bound_zero_burden=g.at_bound.mean(),
                    cp_sat_optimal=g.status.eq("OPTIMAL").mean(),
                    certified=g.certified.mean(),
                    gaps=g.gap.notna().sum(),
                    gap_median=g.gap.median(),
                    gap_q75=g.gap.quantile(0.75),
                    gap_p95=g.gap.quantile(0.95),
                )
            )
    pd.DataFrame(rows).to_csv(out / "certified.csv", index=False)


def weight_contrasts(out: Path) -> None:
    """Retain pairwise dependence across strategies within each perturbation."""
    x = pd.read_csv("results/r1/m2.csv")
    assert len(x) == 1469
    x["family"] = x.scenario.str.extract(r"^([a-z]+)")
    rows = []
    for name, h, a, b in (
        ("couple_switching", "H3", "S1", "S2"),
        ("couple_kit", "H3", "S2_kit", "S2_larger_kit"),
        ("commuter_kit", "H1", "S2_kit", "S2_compact_kit"),
        ("commuter_total", "H1", "S0", "S2"),
        ("parent_total", "H4", "S0", "S2"),
        ("parent_form", "H4", "S0", "S1"),
    ):
        p = x[x.h == h].pivot(
            index=["family", "scenario"], columns="strategy", values=["firth", "adequate"]
        )
        d = pd.DataFrame(
            {
                "area_reduction": p["firth"][a] - p["firth"][b],
                "adequate_gain": p["adequate"][b] - p["adequate"][a],
            }
        )
        for f, g in d.groupby(level=0):
            s = g.area_reduction.dropna()
            rows.append(
                dict(
                    contrast=name,
                    family=f,
                    n=len(g),
                    supported=len(s),
                    area_min=s.min(),
                    area_median=s.median(),
                    area_max=s.max(),
                    area_positive=(s > 0).sum(),
                    adeq_min=g.adequate_gain.min(),
                    adeq_max=g.adequate_gain.max(),
                    adeq_positive=(g.adequate_gain > 0).sum(),
                )
            )
    r = pd.DataFrame(rows)
    r.to_csv(out / "m2_paired.csv", index=False)


def equivalent_area(out: Path, seed: int) -> None:
    """Distinguish refitting, fixed-subset resampling and partial identification."""
    folder = Path("results/expA_f1/analysis_p1")
    q = pd.read_csv(folder / "paired_equivalent_area.csv", low_memory=False)
    m = pd.read_csv(folder / "area_gain_summary.csv", low_memory=False)

    def same_reference(a):
        return a[(a.method == "median_bin_cummax") & (a.pooling == a.reference_pooling)].copy()

    q = same_reference(q)
    m = same_reference(m[m.stratum == "overall"])
    boots = pd.read_csv("results/r1/bootstrap.csv").set_index(["h", "target"])
    refit = pd.read_csv("results/r1/curves.csv")
    refit = refit[(refit.method == "max") & refit.width.eq(2)].set_index("h")
    assert not q.duplicated(["unit_key", "household", "pooling"]).any()
    rows = []
    prefix = "median_delta_ea_identified_positive_m2"
    rng = np.random.default_rng(seed)
    for pool in ("real_plans", "D3", "D1", "D2", "pooled"):
        for hh, g in q[q.pooling == pool].groupby("household"):
            h = hh[:2]
            summary = m[(m.pooling == pool) & (m.household == hh)]
            assert len(summary) == 1
            z = summary.iloc[0]
            lower = g.delta_ea_lower_bound_m2.fillna(g.delta_ea_m2)
            upper = g.delta_ea_upper_bound_m2.fillna(g.delta_ea_m2).where(
                ~g.delta_ea_upper_bound_unbounded, np.inf
            )
            assert lower.notna().all() and (lower >= 0).all() and (lower <= upper + 1e-8).all()
            pos = g.loc[g.identified_positive_area_gain, "delta_ea_m2"].to_numpy()
            assert len(pos) == z.n_identified_positive_gains and len(g) == z.n_units
            all_lo, all_hi = lower.median(), upper.median()
            median = np.median(pos) if len(pos) else np.nan
            assert np.isclose(median, z[prefix], equal_nan=True)
            fixed = [np.nan] * 2
            if len(pos):
                idx = rng.integers(len(pos), size=(1000, len(pos)))
                fixed = np.percentile(np.median(pos[idx], axis=1), [2.5, 97.5])
            original = z[[prefix + "_ci_lo", prefix + "_ci_hi"]].to_numpy(dtype=float)
            refit_ci = original
            good = int(z[prefix + "_successful_bootstraps"])
            if pool == "real_plans":
                # The revision uses the pre-specified D resampling stream for both
                # intervals, including draws that reselect the identified subset.
                assert np.isclose(refit.loc[h, "conditional"], median, equal_nan=True)
                assert np.isclose(refit.loc[h, "mean_lower"], lower.mean())
                assert refit.loc[h, "identified"] == len(pos)
                good = int(boots.loc[(h, "refit"), "valid"])
                refit_ci = boots.loc[(h, "refit"), ["lo", "hi"]]
                fixed = boots.loc[(h, "fixed"), ["lo", "hi"]].to_numpy(float)
            if not len(pos) or good < 800:
                refit_ci = [np.nan] * 2
            rows.append(
                dict(
                    pop=pool,
                    h=h,
                    n=len(g),
                    identified=len(pos),
                    share=len(pos) / len(g),
                    median=median,
                    refit_valid=good,
                    refit_lo=list(refit_ci)[0],
                    refit_hi=list(refit_ci)[1],
                    fixed_lo=fixed[0],
                    fixed_hi=fixed[1],
                    original_refit_lo=original[0],
                    original_refit_hi=original[1],
                    original_valid=int(z[prefix + "_successful_bootstraps"]),
                    median_lower=all_lo,
                    median_upper=all_hi,
                    mean_lower=lower.mean(),
                    unbounded=int(np.isinf(upper).sum()),
                    exact_zero=(g.delta_ea_m2 == 0).sum(),
                )
            )
    pd.DataFrame(rows).to_csv(out / "area_intervals.csv", index=False)


def kit_reuse(data: pd.DataFrame, active: pd.DataFrame) -> pd.DataFrame:
    """Compare the same kits before and after omitting all previously used grid units."""
    if not active.unit_key.is_unique or active["set"].value_counts().to_dict() != {
        "train": 30,
        "heldout": 15,
        "real": 15,
    }:
        raise ValueError("Unexpected kit development cohorts")
    generated = active[active["set"].isin(["train", "heldout"])].set_index("unit_key")
    result = []
    for h, kit in (("H1", "S2_compact_kit"), ("H3", "S2_larger_kit")):
        pair = data[data.h.eq(h) & data.strategy.isin(["S2_kit", kit])]
        if not pair.validator_pass.all() or pair.fciq.isna().any():
            raise ValueError("Unverified kit score")
        q = pair.pivot(index=["unit_key", "area_m2"], columns="strategy", values="fciq")
        if len(q) != 390 or set(q.columns) != {'S2_kit', kit} or q.isna().any().any():
            raise ValueError("Complete matched catalogue and kit layouts are required")
        q = q.reset_index().set_index("unit_key")
        if not q.index.is_unique:
            raise ValueError("Duplicate unit with inconsistent area")
        if set(q.index).intersection(active.unit_key) != set(generated.index):
            raise ValueError("The grid differs from the documented overlap")
        np.testing.assert_allclose(
            q.loc[generated.index, "area_m2"],
            generated.nominal_area_m2,
            atol=1e-6,
            rtol=0,
        )
        assert q.area_m2.value_counts().eq(30).all()
        assert set(q.area_m2) == set(range(8, 21))
        q["catalogue_q"] = q["S2_kit"]
        q["kit_q"] = q[kit]
        q["catalogue_share"] = (q.catalogue_q >= 0.95 - 1e-9).astype(float)
        q["kit_share"] = (q.kit_q >= 0.95 - 1e-9).astype(float)
        q["delta_q"] = q.kit_q - q.catalogue_q
        q["delta_share"] = q.kit_share - q.catalogue_share
        cols = [
            "catalogue_q",
            "kit_q",
            "delta_q",
            "catalogue_share",
            "kit_share",
            "delta_share",
        ]
        for sample, cohort in (("full", q), ("omit_45", q.drop(generated.index))):
            assert len(cohort) == (390 if sample == "full" else 345)
            for left, right in ((8, 20), (8, 12), (13, 16), (17, 20)):
                part = cohort[cohort.area_m2.between(left, right)]
                per_size = part.groupby("area_m2")[cols].mean()
                assert len(per_size) == right - left + 1
                result.append(
                    dict(
                        h=h,
                        kit=kit,
                        sample=sample,
                        band=f"{left}-{right}",
                        n=len(part),
                        sizes=len(per_size),
                        **per_size.mean().to_dict(),
                    )
                )
    return pd.DataFrame(result)


def hk_grid(out: Path) -> None:
    """Enumerate adequacy and quality on each template grid and stated size band."""
    data = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ],
        ignore_index=True,
    )
    assert len(data) == 5070 and data.validator_pass.all()
    assert not data.duplicated(["unit_key", "household", "strategy"]).any()
    data["h"] = data.household.str[:2]
    active = pd.read_csv("results/expK/active_shell_sets.csv")
    kit_reuse(data, active).to_csv(out / "hk_kit_reuse.csv", index=False)
    data["adequate"] = data.fciq >= 0.95 - 1e-9
    data["no_penalty"] = data.fci >= 0.95 - 1e-9
    data["band"] = pd.cut(
        data.area_m2, [7, 12, 16, 20], labels=["8-12", "13-16", "17-20"]
    )
    for grouping in [
        ["h", "strategy"],
        ["h", "strategy", "band"],
        ["h", "strategy", "area_m2"],
    ]:
        a = (
            data.groupby(grouping, observed=True)
            .agg(
                n=("unit_key", "size"),
                adequate=("adequate", "sum"),
                share=("adequate", "mean"),
                fciq_mean=("fciq", "mean"),
                no_penalty=("no_penalty", "mean"),
            )
            .reset_index()
        )
        if grouping[-1] == "area_m2":
            assert a.n.eq(30).all()
        elif grouping[-1] == "strategy":
            assert a.n.eq(390).all() and len(a) == 13
        a.to_csv(out / ("hk_" + grouping[-1] + ".csv"), index=False)


def main(out: Path, seed: int, digest: str) -> None:
    """Write a reproducible scalar source for every result table and the figure grid."""
    out.mkdir(parents=True, exist_ok=True)
    for fn in (descriptive, effects, equivalent_area):
        fn(out, seed)
    for fn in (certificates, weight_contrasts, hk_grid):
        fn(out)
    for stem in (
        "bands_ci",
        "agreement_area_basis",
        "walkway",
        "older_by_source",
        "counts",
        "totals",
        "certified",
        "m2_paired",
        "area_intervals",
        "hk_strategy",
        "hk_kit_reuse",
        "hk_band",
        "hk_area_m2",
    ):
        path = out / (stem + ".csv")
        frame = pd.read_csv(path, float_precision="round_trip")
        frame.assign(config_hash=digest).to_csv(path, index=False)
        print(stem, len(frame))


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("--out", type=Path, default=Path("results/r1/display"))
    a = p.parse_args()
    conf, digest, _ = start_run(a, "19_summaries")
    if not a.dry_run:
        main(a.out, conf["seed"], digest)
