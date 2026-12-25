"""Replay the search diagnostics on identical units at both optimization stages.

With --archive, project the two historical stages from validated layout records.
Otherwise use the projected records supplied with the numerical archive.
"""

from __future__ import annotations

from argparse import ArgumentParser
import json
from pathlib import Path
import tarfile

import numpy as np
import pandas as pd
from tqdm import tqdm

from r1_release_run import options

R = Path("results/r1")
KEY = ["unit_key", "household", "strategy"]
EARLY = {"A": "expA", "F1": "expA_f1"}
METRICS = {"total": ("S2", "S0"), "form": ("S1", "S0"), "time": ("S2", "S1")}
EPS = 1e-8


def extract(path: Path, ids: set[str]) -> None:
    """Recover only diagnostic fields. Check identity, score and status against each stage."""
    need = {}
    for stage, folder in EARLY.items():
        v = pd.read_csv(R.parent / folder / "solutions.csv", low_memory=False)
        v = v[v.unit_key.isin(ids)]
        if stage == "F1":
            v = v[v.household.str.startswith(("H3", "H4"))]
        assert len(v) == len(ids) * (12 if stage == "A" else 6)
        assert v.validator_pass.all() and not v.duplicated(KEY).any()
        for q in v.itertuples():
            need[folder, q.layout_file] = (stage, q)
    assert len(need) == 4320
    rows = []
    with (
        tarfile.open(path, "r|*") as source,
        tqdm(total=len(need), desc="Archived searches") as progress,
    ):
        for member in source:
            p = Path(member.name).parts
            if not member.isfile() or len(p) < 5 or p[-2] != "shared":
                continue
            key = (p[2], p[-1])
            if key not in need:
                continue
            stage, q = need.pop(key)
            layout = json.loads(source.extractfile(member).read())
            solver = layout["solver"]
            assert all(layout[k] == getattr(q, k) for k in [*KEY, "config_hash", "code_hash"])
            assert layout["validator"]["pass"] and abs(layout["fci"] - q.fci_validator) < EPS
            assert solver["status"] == q.status
            rows.append(
                dict(
                    unit_key=q.unit_key,
                    household=q.household,
                    strategy=q.strategy,
                    stage=stage,
                    score=layout["fci"],
                    status=q.status,
                    termination=solver.get("termination"),
                    reach_iterations=solver["reach_iterations"],
                    time_s=solver["time_s"],
                    objective=solver.get("objective"),
                    shared_from_strategy=solver.get("shared_from_strategy"),
                    config_hash=q.config_hash,
                )
            )
            progress.update(1)
    assert not need
    pd.DataFrame(rows).sort_values([*KEY, "stage"]).to_csv(
        R / "matched_archive.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
    )


def attribution(g: pd.DataFrame) -> dict:
    """Count target search outcomes independently of the score selected after sharing."""
    assert g.reach_iterations.notna().all()
    timeout = g.status.eq("TIMEOUT_WITH_INCUMBENT")
    primary = g.termination.eq("primary_bound_incumbent")
    # Match the original run's 0.1 s tolerance for elapsed-time accounting.
    # A retained incumbent can also follow the 30th round well before the cap.
    at_time = g.time_s.ge(g.cap - 0.1)
    at_iteration = g.reach_iterations.eq(30)
    return dict(
        n=len(g),
        timeout_incumbent=int(timeout.sum()),
        at_time_limit=int(at_time.sum()),
        at_round_limit=int(at_iteration.sum()),
        incumbent_at_time_limit=int((timeout & at_time).sum()),
        incumbent_early_round_limit=int((timeout & ~at_time & at_iteration).sum()),
        incumbent_other=int((timeout & ~at_time & ~at_iteration).sum()),
        primary_exit=int(primary.sum()),
        zero_iterations=int(g.reach_iterations.eq(0).sum()),
        with_objective=int(g.objective.notna().sum()),
        no_objective_timeout=int((timeout & g.objective.isna()).sum()),
        shared=int(g.shared_from_strategy.notna().sum()),
        optimal=int(g.status.eq("OPTIMAL").sum()),
        median_seconds=g.time_s.median(),
    )


def measures(v: pd.DataFrame) -> pd.DataFrame:
    """Take differences within each unit and stage before averaging."""
    y = v.pivot(index="unit_key", columns="strategy", values="score").sort_index()
    assert not y.isna().any().any() and y.columns.tolist() == ["S0", "S1", "S2"]
    assert (y >= -EPS).all().all() and (y <= 1 + EPS).all().all()
    for name, (a, b) in METRICS.items():
        y[name] = y[a] - y[b]
        assert y[name].min() >= -EPS
    return y


def describe(y: pd.Series, reference: pd.Series, cells: pd.Series) -> dict:
    """The full-population frequency of each cell weights that cell's mean."""
    assert y.index.equals(reference.index) and not y.isna().any() and not reference.isna().any()
    assert not cells.index.has_duplicates and not y.index.has_duplicates and not cells.isna().any()
    weights = cells.value_counts(normalize=True)
    dy = y - reference
    means = y.groupby(cells.loc[y.index]).mean()
    assert set(means.index) == set(weights.index)
    return dict(
        n=len(y),
        positive=int((y > EPS).sum()),
        exact=int((dy.abs() < EPS).sum()),
        lower=int((dy <= -EPS).sum()),
        higher=int((dy >= EPS).sum()),
        mean=y.mean(),
        standardized=means.dot(weights),
        mean_difference=dy.mean(),
        mean_absolute_difference=dy.abs().mean(),
    )


def compare(
    history: pd.DataFrame,
    trials: pd.DataFrame,
    population: pd.DataFrame,
    pool: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Report every scheduled run against the frozen case on the same input geometry."""
    pop = population.set_index("unit_key")
    assert pop.index.is_unique
    pop["cell"] = (
        pop.source
        + "_"
        + pd.cut(
            pop.nia_m2.round(6), [8, 20, 30, 40, 51], right=False, labels=[8, 20, 30, 40]
        ).astype(str)
    )
    history = history.copy()
    history["cap"] = np.where(history.unit_key.map(pop.nia_m2).le(20 + 1e-8), 120, 30)
    full = pop.source.where(pop.source == "D3", "observed").replace({"D3": "generated"})
    assert set(history.unit_key) == set(trials.unit_key) and set(trials.unit_key) <= set(pop.index)
    assert len(history) == 4320 and len(trials) == 21600
    assert trials.validated.all()
    entries = []
    statuses = []
    for (h, stage), archived in history.groupby(["household", "stage"]):
        final = stage == "F1" or h[:2] in ("H1", "H2")
        current = trials[(trials.household == h) & (trials.stage == stage)]
        assert current.final.eq(final).all()
        group = {(int(m), int(z)): a for (m, z), a in current.groupby(["mult", "seed"])}
        expected = {(1, seed + i) for i in range(3)} | {(2, seed), (4, seed)}
        assert set(group) == expected
        runs = [
            ("archived", 1, seed, archived),
            *(("repeat", m, z, s) for (m, z), s in sorted(group.items())),
        ]
        if pool is not None:
            low = pool[(pool.household == h) & (pool.stage == stage)]
            assert low.final.eq(final).all()
            runs.append(("limited", 1, seed, low))
        for region, cells in pop.groupby(full):
            total = 200 if region == "observed" else 40
            base = measures(archived[archived.unit_key.isin(cells.index)])
            assert len(base) == total and len(cells) == (2109 if region == "observed" else 510)
            for name, mult, z, a in runs:
                q = a[a.unit_key.isin(cells.index)]
                values = measures(q)
                assert values.index.equals(base.index)
                row = dict(
                    pop=region,
                    h=h[:2],
                    stage=stage,
                    final=final,
                    run=name,
                    mult=mult,
                    seed=z,
                )
                for metric in values:
                    entries.append(
                        {
                            **row,
                            "metric": metric,
                            **describe(values[metric], base[metric], cells.cell),
                        }
                    )
                for (s, budget), g in q.groupby(
                    ["strategy", q.unit_key.map(cells.nia_m2).le(20 + 1e-8)]
                ):
                    statuses.append(
                        {
                            **row,
                            "strategy": s,
                            "budget": "small" if budget else "large",
                            **attribution(g),
                        }
                    )
    return pd.DataFrame(entries), pd.DataFrame(statuses)


def run(path: Path | None = None, limited: bool = False) -> None:
    """Check against the released scores and reproduce the planned shifts as a cross-check."""
    d = pd.read_csv(R / "trials2.csv.gz", low_memory=False, float_precision="round_trip")
    h = d[d.kind == "H"]
    if path is not None:
        extract(path, set(h.unit_key))
    v = pd.read_csv(R / "matched_archive.csv.gz", low_memory=False, float_precision="round_trip")
    r = pd.read_csv(
        R.parent / "expA_f1/solutions.csv", low_memory=False, float_precision="round_trip"
    )
    pop = r[["unit_key", "source", "nia_m2"]].drop_duplicates()
    final = v[(v.stage == "F1") | v.household.str.startswith(("H1", "H2"))]
    matched = final.merge(r, on=KEY, validate="1:1")
    assert len(matched) == len(final) == 2880
    assert (matched.score - matched.fci_validator).abs().max() < EPS
    assert (matched.status_x == matched.status_y).all()
    if "main_original_fci" in r:
        a = v[v.stage == "A"].merge(r, on=KEY, validate="1:1")
        assert (a.score - a.main_original_fci.fillna(a.fci_validator)).abs().max() < EPS
    pool = None
    if limited:
        from importlib import import_module

        pool = pd.read_csv(R / "pool_trials.csv.gz", low_memory=False, float_precision="round_trip")
        import_module("24_r1_concurrency").validate(pool, h[h.seed.eq(seed) & h.mult.eq(1)])
    scores, statuses = compare(v, h, pop, pool)
    check = scores[scores.final & scores.run.eq("repeat") & scores.seed.eq(seed)]
    chk = check.pivot(index=["pop", "h", "metric"], columns="mult", values="standardized")
    c = (
        pd.read_csv(R / "h2.csv")
        .rename(columns={"contrast": "metric"})
        .set_index(["pop", "h", "metric"])
    )
    assert len(c) == 24 and c.index.isin(chk.index).all()
    for mult, field in [(2, "mean_shift2"), (4, "shift")]:
        np.testing.assert_allclose(
            chk.loc[c.index, mult] - chk.loc[c.index, 1], c[field], atol=1e-10, rtol=0
        )
    for key, frame in [("matched_scores", scores), ("matched_status", statuses)]:
        assert not frame.isna().any().any()
        frame.assign(config_hash=h.allocation_hash.unique().item()).to_csv(
            R / "display" / (key + ".csv"), index=False
        )
        print(key, len(frame))


seed = json.loads((R.parent / "expA_f1/config_snapshot.json").read_text(encoding="utf8"))["seed"]

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive", type=Path, help="Optional original archive of the saved layouts"
    )
    parser.add_argument(
        "--pool",
        action="store_true",
        help="Include the additional repeat at the historical dispatch limits",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = options(parser, "23_r1_matched")
    if not args.dry_run:
        run(args.archive, args.pool)
