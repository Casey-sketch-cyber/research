"""Summarize recomputed paired trials without modifying the production corpus."""

from pathlib import Path
from itertools import product
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from tqdm import tqdm
from fea.io import prepare_cli, start_run
from fea.households import demanded_hours
from fea.furniture.library import library
from r1_production import seed, new, old, trial, schedule, verify_storage_scale

out = Path("results/r1")
contrasts = {"form": ("S1", "S0"), "time": ("S2", "S1"), "total": ("S2", "S0")}


def save(name, rows):
    """Keep tables attributable to the generating analysis configuration."""
    pd.DataFrame(rows).assign(config_hash=digest).to_csv(out / (name + ".csv"), index=False)


def interval(v):
    """Return equal-tail 95% sample limits."""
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


def cluster_interval(full, sample, rng, B=2000):
    """Add a seed deviation per occurrence after sampling intact sites or shapes."""
    denom = np.zeros(B, dtype=int)
    totals = np.zeros(B)
    cells = {}
    for source, block in full.groupby("source"):
        key = "group_id" if source in ("D1", "D3") else "unit_key"
        group = block.groupby(key).value.agg(["sum", "size"])
        ix = rng.integers(len(group), size=(B, len(group)))
        totals += group["sum"].to_numpy()[ix].sum(axis=1)
        denom += group["size"].to_numpy()[ix].sum(axis=1)
        for label, cell in block.groupby("cell"):
            units = cell.groupby(key).size().reindex(group.index, fill_value=0).to_numpy()
            cells[label] = units[ix].sum(axis=1)
    assert np.array_equal(sum(cells.values()), denom)
    sampling = totals / denom
    for label, counts in cells.items():
        z = sample.loc[sample.cell == label, ["r0", "r1", "r2"]].to_numpy()
        assert len(z) > 0
        err = ((z - z.mean(axis=1, keepdims=True)) * np.sqrt(1.5)).ravel()
        offsets = np.r_[0, counts.cumsum()]
        noise = rng.choice(err, size=int(offsets[-1]))
        totals += np.diff(np.r_[0.0, noise.cumsum()][offsets])
    combined = totals / denom
    lo, hi = interval(combined)
    a, b = interval(sampling)
    mean = full.value.mean()
    return dict(
        cluster_lo=a,
        cluster_hi=b,
        cluster_seed_lo=lo,
        cluster_seed_hi=hi,
        cluster_seed_p=(1 + np.sum(abs(combined - mean) >= abs(mean))) / (B + 1),
    )


def check_rows(j, d):
    """Reject missing, duplicate, unvalidated or off-protocol comparisons."""
    if d["job"] != j or not d["rows"]:
        raise ValueError(f"Missing or misassigned trial {j['id']}")
    verify_storage_scale(j, d["rows"])
    labels = ["A", "F1"] if j["household"][:2] in ("H3", "H4") else ["A"]
    strategies = ["S0"] if j["kind"] == "E" else ["S0", "S1", "S2"]
    expected = [(stage, s) for stage in labels for s in strategies]
    size = len(expected)
    assert not len(d["rows"]) % size
    if j["kind"] != "E":
        assert len(d["rows"]) == size
    for i in range(0, len(d["rows"]), size):
        block = d["rows"][i : i + size]
        assert [(r["stage"], r["strategy"]) for r in block] == expected
        assert len({r.get("extra", 0) for r in block}) == 1
        for r in block:
            assert r["unit_key"] == j["unit_key"] and r["household"] == j["household"]
            assert r["seed"] == j.get("z", seed) and r["mult"] == j.get("mult", 1)
            assert r["scenario"] == j.get("label", "base")
            assert r["validated"] and -1e-9 <= r["score"] <= 1 + 1e-9
            assert r["tb"] >= 0
            objective, bound = r["objective"], r["bound"]
            if objective is None or bound is None:
                assert r["gap"] is None
            else:
                assert np.isclose(r["gap"], abs(bound - objective) / max(1, abs(objective)))
            small = j["nia_m2"] + r.get("extra", 0) <= 20 + 1e-8
            assert r["workers"] == (4 if small else 1)
            assert r["cap"] == (120 if small else 30) * r["mult"]
        final = [r["score"] for r in block if r["stage"] == labels[-1]]
        assert np.all(np.diff(final) >= -1e-8)
    if j["kind"] == "E":
        points = iter(d["rows"][size - 1 :: size])

        def test(value):
            row = next(points)
            assert row["extra"] == value
            return row["score"] >= j["target"] - 1e-9

        for upper in range(2, 21, 2):
            if test(upper):
                lower = upper - 2
                while upper - lower > 0.25:
                    x = (upper + lower) / 2
                    if test(x):
                        upper = x
                    else:
                        lower = x
                break
        assert next(points, None) is None


def h2(t, full, *, publish=True):
    """Summarize production settings, seed spread, paired shifts and combined intervals."""
    cluster_rng = np.random.default_rng(seed)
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
                primary_bound=g.at_bound.mean(),
                workers=g.workers.unique().item(),
                valid=g.validated.sum(),
                gaps=len(gaps),
                q25=gaps.quantile(0.25),
                median=gaps.median(),
                q75=gaps.quantile(0.75),
                p95=gaps.quantile(0.95),
                maximum=gaps.max(),
            )
        )
    if publish:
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
            assert not q.isna().any().any()
            assert set(q.cell) == set(g.cell)
            values = g.assign(value=g[s] - g[b])
            decision = nested(values, q, rng)
            extra = cluster_interval(values, q, cluster_rng)
            extra["cluster_gate"] = bool(
                (extra["cluster_seed_lo"] > 0 or extra["cluster_seed_hi"] < 0)
                and abs(decision["mean"])
                > max(abs(decision["shift_lo"]), abs(decision["shift_hi"]))
            )
            shares = g.cell.value_counts(normalize=True)

            def weighted(column):
                return (q.groupby("cell")[column].mean() * shares).sum()

            decisions.append(
                dict(
                    pop=pop,
                    h=h[:2],
                    contrast=label,
                    seed_sd_mean=weighted("sd"),
                    seed_sd_median=q.sd.median(),
                    seed_sd_q95=q.sd.quantile(0.95),
                    seed_vary=int((q.sd > 1e-10).sum()),
                    mean_shift2=weighted("shift2"),
                    **decision,
                    **extra,
                )
            )
    if publish:
        save("h2_seed", sds)
        save("h2_agreement", agreement)
    final = pd.DataFrame(decisions)
    p = final.loc[
        (final["pop"] == "observed") & (final.contrast == "total"), "cluster_seed_p"
    ].sort_values()
    assert len(p) == 4
    final.loc[p.index, "cluster_seed_holm"] = (p * np.arange(4, 0, -1)).cummax().clip(upper=1)
    if publish:
        save("h2", final)
    return final


def c2(t):
    """Compare each changed schedule to the same units at the same settings."""
    rows = []
    a = t[
        (t.kind == "C") | ((t.kind == "H") & t.in_c.eq(True) & (t.seed == seed) & (t.mult == 1))
    ]
    for (pop, h), g in a.groupby(["pop", "household"]):
        w = g.pivot(index="unit_key", columns=["scenario", "strategy"], values="score")
        x = w["base"]
        assert len(x) == (80 if pop == "observed" else 20)
        assert not x.isna().any().any()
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
                    **{s + "_rate": (y[s] >= 0.95).mean() for s in x},
                    **{s + "_change": (y[s] >= 0.95).mean() - (x[s] >= 0.95).mean() for s in x},
                )
            )
    save("c2", rows)


def e2(t):
    """Use the first successful bracket and its upper endpoint, retaining failures."""
    # Figure S8 is drawn by 21_r1_timed.py using a separate no-match strip.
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
    for h, g in pd.DataFrame(matches).groupby("h"):
        z = g.dropna()
        rho = (
            spearmanr(z.curve, z.extra).statistic
            if len(z) >= 3 and min(z.curve.nunique(), z.extra.nunique()) > 1
            else np.nan
        )
        delta = z.extra - z.curve
        summary.append(
            dict(
                h=h,
                n=len(g),
                matched=len(z),
                censored=len(g) - len(z),
                rho=rho,
                median_curve=z.curve.median(),
                median_static=z.extra.median(),
                median_signed=delta.median(),
                mae=delta.abs().mean(),
                median_abs=delta.abs().median(),
                within_1m2=(delta.abs() <= 1).sum(),
                within_2m2=(delta.abs() <= 2).sum(),
            )
        )
    save("e2", summary)


def main(root):
    """Verify the frozen allocation and all trial payloads before reduction."""
    rows = []
    jobs = json.loads((root / "jobs.json").read_text())
    assert len(jobs) == len({j["id"] for j in jobs}) == 7440
    frozen = pd.read_csv(out / "allocation.csv", float_precision="round_trip", low_memory=False)
    pd.testing.assert_frame_equal(pd.DataFrame(jobs), frozen, check_dtype=False, check_exact=True)
    for j in tqdm(jobs):
        d = json.loads((root / "cache" / (str(j["id"]) + ".json")).read_text())
        check_rows(j, d)
        for r in d["rows"]:
            rows.append(
                {
                    **j,
                    **r,
                    "allocation_hash": j["config_hash"],
                    "storage_scale": r.get("storage_scale", 10),
                    "final": r["stage"] == d["rows"][-1]["stage"],
                }
            )
    t = pd.DataFrame(rows)
    t.to_csv(out / "trials2.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    infer(t)


def check_scalar_trials(t, allocation):
    """Verify each released row against the allocation and the complete solve sequence."""
    assert allocation.id.is_unique and set(t.id) == set(allocation.id)
    assigned = allocation.set_index("id").loc[t.id].reset_index()
    assigned["mult"] = assigned.mult.fillna(1)
    assigned = assigned.rename(columns={"config_hash": "allocation_hash"}).drop(columns="workers")
    pd.testing.assert_frame_equal(
        t[list(assigned)].reset_index(drop=True), assigned, check_dtype=False, check_exact=True
    )
    expected_stage = np.where(t.household.str[:2].isin(["H3", "H4"]), "F1", "A")
    assert t.final.eq(t.stage.eq(expected_stage)).all()
    assert t.extra.notna().eq(t.kind.eq("E")).all()
    assert t.config_hash.notna().all()
    # Convert blanks back to the fields that were absent in the JSON records.
    jobs = {
        row["id"]: {k: v for k, v in row.items() if pd.notna(v)}
        for row in allocation.to_dict("records")
    }
    by_job = {k: [] for k in jobs}
    for row in t.to_dict("records"):
        if row["kind"] != "E":
            del row["extra"]
        for k in ["objective", "bound", "gap"]:
            if pd.isna(row[k]):
                row[k] = None
        by_job[row["id"]].append(row)
    for k, j in jobs.items():
        check_rows(j, {"job": j, "rows": by_job[k]})


def check_storage_audit(t, ledger):
    """Keep all superseded attempts outside the accepted trial population."""
    affected = t[t.storage_scale == 20]
    assert len(affected) == 1200 and affected.id.nunique() == 200
    assert affected.kind.eq("C").all() and affected.household.eq("H4_parent_child").all()
    assert affected.groupby("scenario").id.nunique().to_dict() == {
        "storage0.5": 100,
        "storage1.5": 100,
    }
    fields = ["id", "household", "scenario", "workers"]
    expected = affected[fields].drop_duplicates().sort_values("id").reset_index(drop=True)
    supplied = ledger[fields].sort_values("id").reset_index(drop=True)
    pd.testing.assert_frame_equal(expected, supplied, check_dtype=False, check_exact=True)
    assert ledger.original_scale.eq(10).all() and ledger.corrected_scale.eq(20).all()
    status = ledger.initial_disposition
    assert status.isin(["score_mismatch", "superseded_complete"]).all()
    error = status.eq("score_mismatch")
    for name in ("initial_model_score", "initial_validator_score"):
        assert ledger[name].notna().eq(error).all()
        assert ledger.loc[error, name].between(-1e-9, 1 + 1e-9).all()
    delta = (ledger.initial_model_score - ledger.initial_validator_score).abs()
    assert delta[error].gt(1e-6).all()


def storage_discrepancies(ledger):
    """Check signed discrepancies against attainable storage credits in both snapshots."""
    rows = []
    for label, cases in ledger.groupby("scenario"):
        failed = cases[cases.initial_disposition.eq("score_mismatch")]
        gap = (failed.initial_model_score - failed.initial_validator_score).to_numpy()
        for cfg in [old, new]:
            household = schedule(cfg, "H4_parent_child", label)
            [(day, slot, demand)] = [
                (v, s, d)
                for v in household.variants
                for s in household.slots
                for d in v.demand[s.name]
                if d.need == "storage"
            ]
            weight = day.frequency * slot.hours * demand.weight / demanded_hours(household, day.name)
            exact = demand.units
            coarse = round(exact * 10) / 10
            assert round(exact * 20) == exact * 20
            options = [
                [i * item.storage_units for i in range(item.max_instances + 1)]
                for item in library(cfg["furniture"]).values()
                if item.storage_units
            ]
            supply = np.array(sorted({sum(items) for items in product(*options)}))
            possible = weight * (np.minimum(1, supply / coarse) - np.minimum(1, supply / exact))
            compatible = np.isclose(gap[:, None], possible, rtol=0, atol=1e-12).any(axis=1)
            if not compatible.all():
                raise ValueError(f"Unexplained storage score difference in {label}")
        rows.append(
            dict(
                scenario=label,
                first_attempts=len(cases),
                score_mismatch=len(gap),
                other_superseded=len(cases) - len(gap),
                original_requirement=coarse,
                corrected_requirement=exact,
                min_difference=gap.min() if len(gap) else np.nan,
                max_difference=gap.max() if len(gap) else np.nan,
                compatible=compatible.sum(),
            )
        )
    return rows


def score_frame():
    """Return one paired record per retained plan and household."""
    full = (
        pd.read_csv(
            "results/expA_f1/solutions.csv", low_memory=False, float_precision="round_trip"
        )
        .pivot(
            index=["unit_key", "source", "nia_m2", "household"],
            columns="strategy",
            values="fci_validator",
        )
        .reset_index()
    )
    groups = pd.read_csv("results/corpus/expA_sample.csv").set_index("unit_key").group_id
    full["group_id"] = full.unit_key.map(groups)
    assert full.group_id.notna().all()
    full["pop"] = np.where(full.source == "D3", "generated", "observed")
    full["cell"] = (
        full.source
        + "_"
        + pd.cut(
            full.nia_m2.round(6), [8, 20, 30, 40, 51], labels=[8, 20, 30, 40], right=False
        ).astype(str)
    )
    return full


def infer(t):
    """Repeat all summaries from released scalar trial records."""
    assert t.validated.all() and not t.duplicated(["id", "stage", "strategy", "extra"]).any()
    assert t.id.nunique() == 7440 and t.allocation_hash.nunique() == 1
    ledger = pd.read_csv(out / "storage_correction.csv")
    check_storage_audit(t, ledger)
    save("storage_diagnostics", storage_discrepancies(ledger))
    check_scalar_trials(
        t, pd.read_csv(out / "allocation.csv", float_precision="round_trip", low_memory=False)
    )
    t = t[t.final].copy()
    assert len(t[t.kind == "H"]) == 14400
    assert len(t[t.kind == "C"]) == 7500
    assert t[t.kind == "E"].id.nunique() == 120
    recovered = pd.read_csv(out / "repair.csv").recovered.sum()
    assert t[t.kind == "I"].unit_key.nunique() == recovered
    assert len(t[t.kind == "I"]) == 12 * recovered
    full = score_frame()
    t["pop"] = np.where(t.unit_key.str.startswith("D3"), "generated", "observed")
    h2(t[t.kind == "H"], full)
    c2(t)
    e2(t[t.kind == "E"])
    e = pd.read_csv(out / "exclusion.csv")
    i = t[t.kind == "I"]
    assert len(e) == 12 and e.selected.nunique() == 1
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
    p.add_argument(
        "--summaries-only", action="store_true", help="Read the scalar table in results/r1"
    )
    a = p.parse_args()
    _, digest, _ = start_run(a, "18_inference")
    if not a.dry_run:
        if a.summaries_only:
            infer(
                pd.read_csv(
                    out / "trials2.csv.gz", float_precision="round_trip", low_memory=False
                )
            )
        else:
            main(a.root)
