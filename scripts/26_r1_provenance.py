"""Check sensitivity to all provider-identified ResPlan geometric augmentations.

Obtain split.json from the same ResPlan revision as the verified source ZIP.
Only opaque membership keys are retained. The alternative cohort is a
post hoc diagnostic. None of the original analysis tables is replaced.
"""

from __future__ import annotations

import argparse
import hashlib
from importlib import import_module
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phase07_p1_area import fit_reference, paired_gain
from r1_release_run import options

h2 = import_module("18_r1_inference")
crossing = import_module("18_r1_precision")
bedroom = import_module("19_r1_criterion")
R = Path("results/r1")
C = Path("results/corpus")
PROVIDER = "e2b78fe069aee1ab1e1828a612743f308e3c32a7"
SPLIT = "7761df4ad4c860d7e89d1ef9c7004737cd407615b66ed9cde676d7087108c9a7"
KEYS = R / "d2_augmented_keys.csv"


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, low_memory=False, float_precision="round_trip")


def provider_keys(path: Path, roster: pd.DataFrame) -> set[str]:
    """Reconcile the four provider lists against every D2 source key."""
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != SPLIT:
        raise ValueError("Unexpected ResPlan partition file")
    labels = json.loads(data)
    assert {k: len(v) for k, v in labels.items()} == dict(
        train=13053, val=1632, test=1632, augmented=683
    )
    marked = set()
    seen = set()
    for name, ids in labels.items():
        for i in ids:
            key = "D2:" + hashlib.sha256(str(i).encode()).hexdigest()[:20]
            assert key not in seen
            seen.add(key)
            if name == "augmented":
                marked.add(key)
    assert len(seen) == len(roster) == 17000 and seen == set(roster.unit_key)
    return marked


def source_groups(roster: pd.DataFrame, marked: set[str], full: pd.DataFrame):
    """Count intersections before using any outcome values."""
    retained = set(full.loc[full.source == "D2", "unit_key"])
    eligible = set(roster.loc[roster.include, "unit_key"])
    sampled = set(roster.loc[roster.in_expA_sample, "unit_key"])
    assert sampled == eligible and retained <= sampled
    assert len(eligible) == 884 and len(retained) == 873
    raw_n = int(read(C / "counts.csv").set_index("source").loc["D2", "total"])
    assert raw_n == 17000 and len(marked) == 683
    rows = [dict(stage="source", n=raw_n, augmented=len(marked))]
    for label, members in [
        ("eligible", eligible),
        ("screen_fail", eligible - retained),
        ("retained", retained),
        ("HCEI", set(read(R / "allocation.csv").unit_key) & sampled),
        ("sampled_layouts", set(read(R / "expert_full.csv").unit_key) & sampled),
    ]:
        rows.append(dict(stage=label, n=len(members), augmented=len(members & marked)))
    assert [r["augmented"] for r in rows] == [683, 7, 2, 5, 0, 0]
    d2 = full[full.source == "D2"]
    for cell, subset in d2.groupby("cell"):
        keys = set(subset.unit_key)
        rows.append(
            dict(stage="retained_" + cell, n=len(keys), augmented=len(keys & marked))
        )
    return pd.DataFrame(rows).assign(unmarked=lambda f: f.n - f.augmented)


def points(data: pd.DataFrame) -> pd.DataFrame:
    """Refit the area references and Firth crossings within each cohort."""
    values = []
    for name, group in data.loc[data.source != "D3"].groupby("household"):
        area = group.nia_m2.to_numpy()
        score = group.S0.to_numpy()
        ref = fit_reference(area, score)
        bounds = paired_gain(ref, score, group.S2.to_numpy())
        identified = bounds["identified_positive_area_gain"]
        lower = bounds["delta_ea_lower_bound_m2"]
        upper = np.where(
            bounds["delta_ea_upper_bound_unbounded"], np.inf, bounds["delta_ea_m2"]
        )
        record = dict(
            h=name[:2],
            n=len(area),
            static_full=np.mean(score >= 1 - 1e-9),
            static_adequate=np.mean(score >= 0.95 - 1e-9),
            identified=identified.sum(),
            median=(
                np.median(bounds["delta_ea_m2"][identified])
                if identified.any()
                else np.nan
            ),
            median_lower=np.median(lower),
            median_upper=np.median(upper),
            mean_lower=np.mean(lower),
        )
        for s in ["S0", "S1", "S2"]:
            y = (group[s].to_numpy() >= 0.95 - 1e-9).astype(float)
            fitted = crossing.fit_batch(area, y, np.ones((1, len(y)), dtype=int))[0]
            record["a_" + s] = fitted
            record["supported_" + s] = np.isfinite(fitted)
        values.append(record)
    return pd.DataFrame(values)


def rooms(cases: pd.DataFrame) -> pd.DataFrame:
    """Repeat the window-based criterion on all plans with a bedroom label."""
    have = cases.loc[cases.n_rooms > 0].copy()
    have["two"] = have.places >= 2
    rng = np.random.default_rng(h2.seed)
    return pd.DataFrame(
        [
            v
            for adjust in (False, True)
            for v in bedroom.compare(have, "window", adjust, rng)
        ]
    )


def confirm(unrestricted, gains, beds):
    """Stop unless all unrestricted controls agree with the study tables."""

    def check(a, b):
        for field in b.columns:
            assert field in a.columns
            if pd.api.types.is_numeric_dtype(b[field]):
                np.testing.assert_allclose(
                    a[field], b[field], atol=1e-8, rtol=0, err_msg=field
                )
            else:
                assert a[field].tolist() == b[field].tolist(), field

    old = read(R / "h2.csv").drop(columns="config_hash")
    check(unrestricted, old)
    prior = (
        read(R / "display/area_intervals.csv").query("pop=='real_plans'").set_index("h")
    )
    k = ["n", "identified", "median", "median_lower", "median_upper", "mean_lower"]
    check(gains.set_index("h").loc[prior.index], prior[k])
    crossings = read(R / "crossings_precision.csv")
    ref = crossings[
        (crossings["pop"] == "observed")
        & (crossings.tau == 0.95)
        & (crossings.right == "single")
    ]
    assert len(ref) == 12
    for r in ref.itertuples():
        d = gains.set_index("h").loc[r.h]
        assert bool(r.supported) == bool(d["supported_" + r.left])
        np.testing.assert_allclose(d["a_" + r.left], r.point, atol=1e-6, rtol=0)
    oldbeds = (
        read(R / "bedroom_convergence.csv")
        .query("rule=='window'")
        .drop(columns="config_hash")
    )
    check(beds, oldbeds)


def run(split: Path | None):
    roster = read(C / "corpus_units.csv").query("source=='D2'")
    if split:
        marked = provider_keys(split, roster)
    else:
        x = read(KEYS)
        assert len(x) == 683 and x.unit_key.is_unique and x.split_sha256.eq(SPLIT).all()
        marked = set(x.unit_key)
    full = h2.score_frame()
    coverage = source_groups(roster, marked, full)
    frozen = read(R / "trials2.csv.gz")
    runs = frozen[(frozen.kind == "H") & frozen.final]
    assert len(runs) == 14400 and not runs.unit_key.isin(marked).any()
    criterion = read(R / "bedroom_cohort.csv")
    assert set(criterion.unit_key) == set(full.loc[full.source == "D2", "unit_key"])
    # Reuse the original common settings digest, not a per-arm override.
    digest = read(R / "h2.csv").config_hash.unique().item()
    tables = {"d2_contrasts": [], "d2_area": [], "d2_criterion": []}
    for pop, exclude in [("original", set()), ("omit_augmented", marked)]:
        x = full[~full.unit_key.isin(exclude)]
        fitted = h2.h2(runs, x, publish=False)
        area = points(x)
        related = rooms(criterion[~criterion.unit_key.isin(exclude)])
        if pop == "original":
            confirm(fitted, area, related)
        obs = fitted.loc[fitted["pop"] == "observed"].drop(columns="pop")
        assert len(obs) == 12 and obs.sampled.eq(200).all()
        for target, result in zip(tables, [obs, area, related], strict=True):
            tables[target].append(result.assign(cohort=pop))
    totals = {k: pd.concat(v, ignore_index=True) for k, v in tables.items()}
    totals["d2_counts"] = coverage
    changes = totals["d2_contrasts"].set_index(["cohort", "h", "contrast"])
    a, b = changes.loc["original"], changes.loc["omit_augmented"]
    assert a.index.equals(b.index)
    print("Largest absolute difference in means", abs(a["mean"] - b["mean"]).max())
    print(
        "Decisions changed",
        (a.interpret != b.interpret).sum(),
        (a.cluster_gate != b.cluster_gate).sum(),
    )
    if split:
        pd.DataFrame({"unit_key": sorted(marked)}).assign(
            split_sha256=SPLIT, config_hash=digest
        ).to_csv(KEYS, index=False, lineterminator="\n")
    for target, values in totals.items():
        values.assign(config_hash=digest).to_csv(
            R / (target + ".csv"), index=False, lineterminator="\n"
        )
    print(coverage.to_string(index=False))
    print(
        totals["d2_contrasts"][
            [
                "cohort",
                "h",
                "contrast",
                "n",
                "mean",
                "interpret",
                "cluster_gate",
                "cluster_seed_holm",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--split",
        type=Path,
        help="Provider split.json paired with the full corpus roster",
    )
    mode.add_argument(
        "--summaries-only", action="store_true", help="Use released opaque flags"
    )
    parser.add_argument("--dry-run", action="store_true")
    args = options(parser, "provenance")
    if not args.dry_run:
        run(args.split)
