"""Assemble exact source strings for the writing team."""

from pathlib import Path
import pandas as pd
from fea.io import prepare_cli, start_run

out = Path("results/r1")
lines = [
    "# Revision evidence by research question",
    "",
    "Values are fractions unless labelled otherwise. Intervals are 95% percentile intervals where supplied. A dash denotes no estimate. S1 minus S0 is form, S2 minus S1 is time and S2 minus S0 is total. Paths without directories refer to results/r1. The historical short searches measure stress only.",
    "",
]


def section(title):
    lines.extend(
        [
            "",
            "## " + title,
            "",
            "Quantity | Value with interval where available | n | Source file | Analysis ID",
            "---|---|---|---|---",
        ]
    )


def row(key, value, n, file, code):
    lines.append(f"{key} | {value} | {n} | {file} | {code}")


def table(code, name, labels, n, values, query=None):
    f = name + ".csv"
    x = pd.read_csv((Path(f) if "/" in f else out / f), dtype=str, keep_default_na=False)
    if query is not None:
        x = x[query(x)]
    for d in x.to_dict("records"):
        key = " ".join(d[k] for k in labels.split())
        v = ", ".join(k + "=" + (d[k] or "—") for k in values.split())
        row(key, v, d.get(n, n), f, code)


def write():
    section("Corpus and validity checks")
    for f in ["corpus", "sample", "screen", "production", "hk"]:
        table("N2", "match_" + f, "source", "frozen", "matched rate")
    table("I", "selection", "source sample", "n", "median_area rooms one_room kitchen_dining")
    table(
        "I2",
        "i2",
        "h strategy",
        "selected",
        "retained adequate lower recovered additional_adequate with_repair",
    )
    table("G", "mutations", "class metres", "1", "flag detected rejected fci")
    x = pd.read_csv(out / "expert.csv")
    row("Expert sample", "Ratings pending", len(x), "expert.csv", "G")
    section("RQ1 · Service, strategy contrasts and computation")
    table("H2", "h2", "pop h contrast", "n", "mean lo hi sampled shift shift_lo shift_hi interpret")
    table("H2", "h2_agreement", "pop h strategy", "n", "signed mae exact max_abs")
    table("H2", "h2_quality", "strategy cap mult", "n", "optimal gaps q25 median q75 p95 maximum")
    table("H", "proof", "strategy", "n", "optimal primary_bound")
    table("H", "quality", "strategy", "n", "valid optimal gaps median_gap max_gap")
    table("H", "uncertainty", "h contrast", "—", "change expanded_low expanded_high detectable")
    table("J", "effects", "mode h contrast", "2109", "mean lo hi p holm")
    table("A/K/L", "bands", "pop h band", "n", "static delta burden")
    table("K", "burden", "h", "n", "mean rho")
    table("B", "overlap", "h bin strategy", "observed", "shells median_obs median_shell ks")
    table(
        "C2",
        "c2",
        "pop h scenario",
        "n",
        "changed base total change S0_base S0_change S1_base S1_change S2_base S2_change",
    )
    table("C", "schedules", "h strategy variable", "size", "mean min max")
    table("Sensitivity", "older", "ablation strategy", "n", "passed fci tb")
    section("RQ2 · Area indices, support and threshold crossings")
    table(
        "D",
        "results/expA_f1/analysis_p1/area_gain_summary",
        "pooling household",
        "n_units",
        "n_fci_improved n_identified_positive_gains n_lower_support_limited_gains n_right_censored_gains median_delta_ea_identified_positive_m2 median_delta_ea_identified_positive_m2_ci_lo median_delta_ea_identified_positive_m2_ci_hi",
        lambda x: (x.pooling == x.reference_pooling)
        & (x.method == "median_bin_cummax")
        & (x.stratum == "overall"),
    )
    table(
        "D", "curves", "h method width", "2109", "identified share conditional median_lower mean_lower"
    )
    table("D", "bootstrap", "h target", "valid", "lo hi")
    table("E", "concordance", "", "n", "matched rho")
    table("E2", "e2", "h", "n", "matched censored rho")
    table("F", "crossings", "pop h tau left right", "—", "a_left a_right difference supported")
    table(
        "F",
        "agreement",
        "pop h strategy tau cutoff",
        "n",
        "agreement below_and_adequate above_and_inadequate",
    )
    section("RQ3 · Hong Kong models and fixed kits")
    table(
        "HK",
        "results/g3_review_k3/hk_scenario_summary",
        "household strategy",
        "n_shells",
        "adequate_share a_min a_min_status ci_lo ci_hi delta_a_min_vs_S0_m2 delta_ci_lo delta_ci_hi mean_shell_gap_reduction_m2",
    )
    table(
        "K3",
        "results/g3_review_k3/hk_h3_size_bands",
        "area_min_m2 area_max_m2",
        "n_pairs",
        "kit_mean_fciq catalogue_mean_fciq kit_adequate catalogue_adequate",
    )
    table(
        "K3",
        "results/g3_review_k3/paired_effects",
        "household cohort kit_id",
        "n_pairs",
        "mean_kit_minus_catalogue ci_lo ci_hi kit_adequate catalogue_adequate",
    )
    table("M", "weights", "h strategy penalty", "n", "adequate")
    table("M2", "m2_agreement", "h strategy", "n", "mae signed equal frozen rerun")
    x = pd.read_csv(out / "m2.csv", dtype=str)
    for (h, s), g in x.groupby(["h", "strategy"]):
        for scenario, sub in [
            ("equal", g[g.scenario == "equal"]),
            ("one at a time", g[g.scenario.str.startswith("dim")]),
            ("Dirichlet", g[g.scenario.str.startswith("draw")]),
        ]:
            vals = sub.adequate.tolist()
            row(
                f"{h} {s} {scenario}",
                f"Adequacy range {min(vals,key=float)} to {max(vals,key=float)}",
                g.n.iloc[0],
                "m2.csv",
                "M2",
            )
    lines.extend(["", Path("reports/R1_INTERPRETATION.md").read_text(encoding="utf-8-sig")])
    (out / "SUMMARY_FOR_WRITING.md").write_text("\n".join(lines), encoding="utf8")


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    a = p.parse_args()
    start_run(a, "18_writing")
    if not a.dry_run:
        write()
