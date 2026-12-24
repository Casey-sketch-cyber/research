"""Reconstruct numerical supporting tables from configuration and case-level records.

The regression metrics use only point-identified labels. Lower-bound cases
remain in the denominator checks and the separate violation count.
"""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import yaml
from phase11d_k3_analysis import paired_effect

R = Path("results")
K = R / "g3_review_k3"
N = {
    "H1": "Single commuter",
    "H2": "Single remote worker",
    "H3": "Couple",
    "H4": "Parent and child",
}
names = {
    "H1_kit_01": "Compact commuter kit",
    "H1_kit_02": "Matched-search commuter kit",
    "H3_kit_02": "Larger couple kit",
    "catalogue": "Catalogue",
}


def metrics(out):
    # Restore the stored precision of the two neural predictors. CSV decimal
    # text represents float32 values for these columns and float64 elsewhere.
    pred = pd.read_csv(
        R / "expC/predictions.csv",
        float_precision="round_trip",
        dtype={"y_pred_mlp_features": "float32", "y_pred_gnn_graph": "float32"},
    )
    frozen = pd.read_csv(R / "expC/metrics.csv")
    keys = ["test_set", "household", "target", "model"]
    assert len(pred) == (172 + 873 + 510) * 12
    assert not pred.duplicated(keys[:3] + ["unit_key"]).any()
    assert len(frozen) == 144 and not frozen.duplicated(keys).any()
    assert pred.loc[pred.test_set == "D1_test", "group_id"].nunique() == 70
    positions = pred.groupby(keys[:3])
    rows = []
    for v in frozen.itertuples():
        g = positions.get_group((v.test_set, v.household, v.target))
        identified = g.label_status == "identified"
        name = "y_pred_" + v.model
        y = g.loc[identified, "y_true"].to_numpy()
        fit = g.loc[identified, name].to_numpy()
        assert np.isfinite(y).all() and np.isfinite(fit).all()
        residual = y - fit
        assert len(g) == v.n_total and len(y) == v.n_evaluated
        assert (~identified).sum() == v.n_bound_only
        violations = (
            g.loc[~identified, name] + 1e-9 < g.loc[~identified, "y_lower_bound"]
        ).sum()
        if v.n_bound_only:
            assert violations == v.n_bound_violations
        a = dict(
            mae=np.mean(abs(residual)),
            rmse=np.sqrt(np.mean(residual**2)),
            r2=(
                (1 - np.sum(residual**2) / np.sum((y - y.mean()) ** 2))
                if np.sum((y - y.mean()) ** 2) > 1e-14
                else np.nan
            ),
            spearman=(
                spearmanr(y, fit).statistic
                if np.ptp(y) > 1e-10 and np.ptp(fit) > 1e-10
                else np.nan
            ),
        )
        for k, value in a.items():
            np.testing.assert_allclose(
                value,
                getattr(v, k),
                rtol=1e-8,
                atol=1e-8,
                equal_nan=True,
                err_msg=f"{v.test_set} {v.household} {v.target} {v.model} {k}",
            )
        adequate = y >= 0.95 - 1e-9
        auc = (
            roc_auc_score(adequate, fit)
            if v.target.startswith("fci_") and len(set(adequate)) == 2
            else np.nan
        )
        rows.append(
            dict(
                test_set=v.test_set,
                household=v.household,
                target=v.target,
                model=v.model,
                n_evaluated=len(y),
                n_bound_only=int((~identified).sum()),
                n_bound_violations=int(violations),
                **a,
                infer_ms_per_unit=v.infer_ms_per_unit,
                roc_auc=auc,
            )
        )
    data = pd.DataFrame(rows)
    data.to_csv(out / "model_performance.csv", index=False)
    models = {
        "linear_area": "Area-only linear",
        "gbm_features": "LightGBM",
        "mlp_features": "Tabular MLP",
        "gnn_graph": "GraphSAGE",
    }
    targets = {"fci_S0": "S0 FCI", "fci_S2": "S2 FCI", "saving_m2": "ΔEA (m²)"}

    def fmt(x, n=3):
        return "—" if pd.isna(x) else f"{x:.{n}f}".replace("-", "−")

    rows = []
    use = data[data.test_set.eq("D1_test")].copy()
    use["h"] = use.household.str[:2]
    use = use.set_index(["h", "target", "model"])
    for h in N:
        for target in targets:
            for model in models:
                v = use.loc[(h, target, model)]
                rows.append(
                    [
                        N[h],
                        targets[target],
                        models[model],
                        int(v.n_evaluated),
                        int(v.n_bound_only),
                        fmt(v.mae),
                        fmt(v.rmse),
                        fmt(v.r2),
                        fmt(v.spearman),
                        fmt(v.infer_ms_per_unit, 4),
                        fmt(v.roc_auc),
                    ]
                )
    return rows


def library():
    f = yaml.safe_load(Path("config/furniture.yaml").read_text(encoding="utf8"))
    src = pd.read_csv(R / "furniture/abo_dimension_check.csv").set_index(
        ["item", "state"]
    )
    labels = {
        "sleep_1": "Single sleeping",
        "sleep_2": "Double-occupancy sleeping",
        "storage": "Storage",
        "work_1": "Individual work",
        "dine_2": "Two-person dining",
        "dine_4": "Four- or two-person dining",
        "lounge_2": "Two-person lounging",
        "lounge_1": "One-person lounging",
    }
    rows = []
    for kind in ["static_items", "transformable_items"]:
        for item, spec in f[kind].items():
            states = spec["states"] if "states" in spec else {"static": spec}
            for state, x in states.items():
                serves = spec["serves"] if state == "static" else spec["serves"][state]
                cap = ", ".join(
                    labels[q]
                    for q in serves
                    if not (q == "dine_2" and "dine_4" in serves)
                )
                cap = cap.replace(", Individual", ", individual") or "—"
                count = f["max_instances"].get(item, f["max_instances"]["default"])
                g = src.loc[(item, state)]
                np.testing.assert_allclose(
                    x["footprint"], [g.config_w, g.config_d], rtol=0, atol=1e-9
                )
                dims = " × ".join(f"{q:.2f}" for q in x["footprint"])
                clear = (
                    ", ".join(
                        f"{k} {d:.2f}" for k, d in (x.get("clearance") or {}).items()
                    )
                    or "—"
                )
                strat = "S0, S1, S2" if state == "static" else "S1, S2"
                flag = (
                    g.flag.replace("_", " ")
                    .replace(";", "; ")
                    .capitalize()
                    .replace("iqr", "IQR")
                )
                rows.append(
                    [
                        item.replace("_", " "),
                        state,
                        dims,
                        clear,
                        cap,
                        strat,
                        count,
                        flag,
                    ]
                )
    assert len(rows) == 23
    return rows


def search():
    names = {
        "cp_sat": "Standalone CP-SAT",
        "greedy_footprint": "Greedy footprint",
        "simulated_annealing": "Simulated annealing",
        "production": "Production pipeline (S0–S2)",
    }
    q = pd.read_csv(R / "r1/display/benchmark_summary.csv")
    assert len(q) == 4
    return [
        [
            names[v.method],
            v.n,
            f"{v.n_valid/v.n:.1%}",
            f"{v.mean:.4f}",
            f"{v.median:.4f}",
            f"{v.runtime_mean:.2f}",
            f"{v.runtime_median:.2f}",
            (
                "Accepted production S0 + S1 + S2 recorded solve time"
                if v.method == "production"
                else "Standalone S2 elapsed including preparation and validation"
            ),
        ]
        for v in q.itertuples()
    ]


def deficits():
    """Delineate the two benchmark denominators and the annealing comparison."""
    p = pd.read_csv(R / "r1/display/benchmark_pairs.csv")
    q = (
        pd.read_csv(R / "r1/display/benchmark_summary.csv")
        .set_index("method")
        .loc["production"]
    )
    assert len(p) == q.n and p.matches_highest.sum() == q.n_tied_or_best
    assert (~p.matches_highest).sum() == q.n_below_best
    groups = [
        ("All pairs", p),
        ("Production reached the highest score", p[p.matches_highest]),
        ("Production below the highest score", p[~p.matches_highest]),
    ]
    rows = []
    for label, z in groups:
        rows.append(
            [
                label,
                len(z),
                f"{z.production.mean():.4f}",
                f"{z.highest_score.mean():.4f}",
                f"{z.deficit.mean():.4f}",
                f"{z.difference_vs_annealing.mean():+.4f}".replace("-", "−"),
            ]
        )
    return rows


def selection():
    x = pd.read_csv(K / "training_best.csv")
    assert len(x) == 540 and not x.duplicated(["unit_key", "household", "kit_id"]).any()
    assert ((x.fciq >= 0.95 - 1e-9) == x.adequate).all()
    rows = []
    for hh, g in x.groupby("household"):
        kits = g.pivot(index="unit_key", columns="kit_id", values="fciq")
        assert kits.shape == (30, 9) and kits.notna().all().all()
        rank = kits.mean().sort_values(ascending=False).index
        cat = kits.catalogue
        sel = kits[rank[0]]
        bespoke = kits.max(axis=1)
        share = (sel.mean() - cat.mean()) / (bespoke.mean() - cat.mean())
        count = lambda d: str(int((d >= 0.95 - 1e-9).sum())) + "/30"
        rows.append(
            [
                N[hh[:2]],
                names[rank[0]],
                names[rank[1]],
                f"{cat.mean():.4f}",
                f"{sel.mean():.4f}",
                f"{bespoke.mean():.4f}",
                f"{share:.1%}",
                f"{count(sel)} vs {count(cat)} ({count(bespoke)})",
            ]
        )
    return rows


def transfer(out):
    config = yaml.safe_load(Path("config/project.yaml").read_text(encoding="utf8"))
    opts = config["experiments"]["bootstrap"]
    q = pd.read_csv(K / "paired_cases.csv")
    p = pd.read_csv(K / "paired_effects.csv")
    assert len(q) == 990 and len(p) == 11
    np.testing.assert_allclose(
        q.kit_fciq - q.catalogue_fciq, q.kit_minus_catalogue_fciq, atol=1e-9, rtol=0
    )
    for name in ["kit", "catalogue"]:
        assert (q[name + "_adequate"] == (q[name + "_fciq"] >= 0.95 - 1e-9)).all()
    data = []
    for (h, group), g in q.groupby(["household", "cohort"], sort=False):
        assert g.unit_key.is_unique and g.kit_id.nunique() == 1
        data.append(
            paired_effect(
                g.reset_index(drop=True), config["seed"], opts["n"], opts["ci"]
            )
        )
    effects = pd.DataFrame(data)
    index = ["household", "cohort"]
    pd.testing.assert_frame_equal(
        effects.sort_values(index).reset_index(drop=True),
        p[effects.columns].sort_values(index).reset_index(drop=True),
        check_dtype=False,
        rtol=0,
        atol=1e-8,
    )
    effects.to_csv(out / "training_transfer.csv", index=False)
    labels = {
        "training_equal_effort": "Training, matched extra search",
        "training_best_available": "Training, best saved",
        "training_confirmation": "Training, original confirmation",
        "heldout": "Held-out generated shells",
        "real": r"Observed plans ($\le 20\text{ m}^2$)",
        "hong_kong": "Hong Kong model shells",
    }
    rows = []
    fmt = lambda v: f"{v:+.4f}".replace("-", "−")
    for v in effects.sort_values("household", kind="stable").itertuples():
        rows.append(
            [
                N[v.household[:2]],
                names[v.kit_id],
                labels[v.cohort],
                v.n_pairs,
                f"{fmt(v.mean_kit_minus_catalogue)} [{fmt(v.ci_lo)}, {fmt(v.ci_hi)}]",
                f"{v.kit_better} / {v.equal} / {v.kit_worse}",
                f"{v.kit_adequate} vs {v.catalogue_adequate}",
                f"{v.adequate_kit_only} / {v.adequate_catalogue_only}",
            ]
        )
    return rows


def scenarios():
    q = pd.read_csv(R / "r1/display/hk_area_m2.csv").set_index(
        ["h", "strategy", "area_m2"]
    )
    assert q.n.eq(30).all() and len(q) == 169
    cols = [
        ("H1", "S0"),
        ("H1", "S2"),
        ("H1", "S2_kit"),
        ("H1", "S2_compact_kit"),
        ("H3", "S0"),
        ("H3", "S1"),
        ("H3", "S2"),
        ("H3", "S2_kit"),
        ("H3", "S2_larger_kit"),
    ]
    table = [
        [i] + [str(int(q.loc[(h, s, i), "adequate"])) + "/30" for h, s in cols]
        for i in range(8, 21)
    ]
    total = ["**Overall (8–20, $n = 390$)**"]
    for h, s in cols:
        n = int(q.loc[(h, s), "adequate"].sum())
        detail = f" ({n}/390)" if s.startswith("S2_") else ""
        total.append(f"**{n/390:.1%}{detail}**")
    return table + [total]


def selection_checks(folder):
    """Replicate the site limit, screening denominators and timed stratum weights."""
    raw = pd.read_csv(
        R / "corpus/corpus_units.csv",
        usecols=["include", "in_expA_sample", "group_id", "source", "unit_key"],
    )
    keep = raw.loc[raw.include].copy()
    selected = keep[keep.in_expA_sample]
    count = (
        keep.loc[keep.source.eq("D1")]
        .groupby("group_id")
        .in_expA_sample.agg(["size", "sum"])
    )
    assert count["sum"].eq(count["size"].clip(upper=5)).all()
    count["site_size"] = np.where(count["size"] <= 5, "one_to_five", "six_or_more")
    distribution = (
        count.groupby("site_size")
        .agg(
            sites=("size", "size"),
            eligible=("size", "sum"),
            selected=("sum", "sum"),
            largest_site=("size", "max"),
        )
        .reset_index()
    )
    distribution["unselected"] = distribution.eligible - distribution.selected
    distribution.to_csv(folder / "site_cap.csv", index=False)
    frame = pd.read_csv(R / "r1/raster_checks.csv")
    archive = pd.read_csv(R / "r1/rescreen_archive.csv")
    cross = frame.merge(
        archive, on=["unit_key", "source", "reason", "matched"], validate="1:1"
    )
    assert (
        len(selected) == len(frame) == len(archive) == len(cross) == 2742
        and cross.matched.all()
    )
    assert set(cross.unit_key) == set(selected.unit_key)
    sample = pd.read_csv(R / "expA_f1/sample.csv")
    assert len(sample) == 2619 and set(sample.unit_key) == set(
        cross.loc[cross.reason.eq("evaluable"), "unit_key"]
    )
    jobs = pd.read_csv(R / "r1/allocation.csv", low_memory=False)
    assert jobs.id.nunique() == len(jobs) == 7440
    h = jobs[jobs.kind.eq("H") & jobs.mult.eq(4)]
    assert len(h) == 960 and h.unit_key.nunique() == 240
    for col in ["band", "workers", "in_c"]:
        assert h.groupby("unit_key")[col].nunique().eq(1).all()
    cohort = h.drop_duplicates("unit_key").set_index("unit_key")
    assert cohort.in_c.sum() == 100
    assert set(cohort[cohort.in_c.eq(True)].index) == set(
        jobs.loc[jobs.kind.eq("C"), "unit_key"]
    )
    sample["band"] = pd.cut(
        sample.nia_m2.round(6), [8, 20, 30, 40, 51], labels=[8, 20, 30, 40], right=False
    ).astype(int)
    sample["pop"] = np.where(sample.source.eq("D3"), "generated", "observed")
    sample["replicated"] = sample.unit_key.isin(cohort.index)
    sample["schedule"] = sample.unit_key.isin(cohort[cohort.in_c.eq(True)].index)
    sample["short_stride"] = sample.nia_m2.le(20 + 1e-8)
    a = sample[sample.replicated].set_index("unit_key").loc[cohort.index]
    assert (
        a.band.eq(cohort.band).all() and a.short_stride.eq(cohort.workers.eq(4)).all()
    )
    assert set(sample.unit_key).issuperset(cohort.index)
    cells = (
        sample.groupby(["pop", "source", "band"])
        .agg(
            full=("unit_key", "size"), h2=("replicated", "sum"), c2=("schedule", "sum")
        )
        .reset_index()
    )
    cells["population_weight"] = cells.full / cells.groupby("pop").full.transform("sum")
    assert (cells.c2 > 0).all() and (cells.h2 >= cells.c2).all()
    cells.to_csv(folder / "sample_allocation.csv", index=False)


def run(out: Path):
    out.mkdir(exist_ok=True, parents=True)
    result = R / "r1/display"
    selection_checks(result)
    tables = {
        "S1_table": library(),
        "S2_table": search(),
        "S2_table_b": deficits(),
        "S3_table_a": selection(),
        "S3_table_b": transfer(result),
        "S3_table_c": scenarios(),
        "S4_table": metrics(result),
    }
    # Delimited UTF-8 rows can be compared against formatted publication tables.
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(out / (name + ".csv"), header=False, index=False)
        print(name, len(rows))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    from r1_release_run import options

    a = options(p, "20_r1_support")
    if not a.dry_run:
        run(a.out)
