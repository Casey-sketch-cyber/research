"""Create a neutral, source-linked numerical index from the archived analyses.

Produce the release index only after the timed records and displays exist.
For a private check of the other sections use --untimed with an explicit --out.
"""

from __future__ import annotations
from pathlib import Path
import re

import numpy as np
import pandas as pd

from fea.io import prepare_cli, start_run

ROOT = Path("results/r1")
NAMES = {"H1": "commuter", "H2": "remote worker", "H3": "couple", "H4": "parent and child"}


def path(name: str) -> Path:
    p = Path(name + ".csv")
    return p if p.parts[0] == "results" else ROOT / p


def read(name):
    return pd.read_csv(path(name), low_memory=False)


def show(x):
    if pd.isna(x) or x == "":
        return "—"
    if isinstance(x, (float, np.floating)):
        if x == 0:
            return "0"
        return f"{x:.9g}"
    return str(x).replace("|", "\\|").replace("\n", " ")


class Index:
    """Group quantities by question and keep the analysis denominator explicit."""

    def __init__(self, untimed):
        self.lines = [
            "# Numerical evidence by research question",
            "",
            "All source paths are relative to the repository root. Values here use up to nine significant digits. The CSV files preserve the stored precision. A dash indicates an unavailable or inapplicable result. Shares are fractions. Areas use m².",
            "",
            "H1 is a single commuter, H2 a single remote worker, H3 a couple and H4 a parent and child. The analysis ID H2 denotes a repeated-search experiment. Total is S2 − S0, form is S1 − S0 and time is S2 − S1. The observed plans are D1 and D2. D3 and the separate Hong Kong grid are generated.",
            "",
            "The primary family comprises the four observed total effects. Other comparisons are exploratory. Intervals are percentile intervals unless stated otherwise. Ranges of bounds and of design perturbations are separate from sampling intervals.",
        ]
        if untimed:
            self.lines += [
                "",
                "Internal check. The timed experiments are omitted in this version.",
            ]
        self.sources = set()
        self.untimed = untimed

    def section(self, title, note=""):
        self.lines.extend(["", "## " + title])
        if note:
            self.lines += ["", note]
        self.lines += [
            "",
            "Quantity | Value with interval where available | n | Source file | Analysis ID",
            "---|---|---:|---|---",
        ]

    def row(self, key, value, n, source, code):
        p = path(source)
        if p not in self.sources:
            if not p.is_file():
                raise FileNotFoundError(p)
            self.sources.add(p)
        self.lines.append(f"{key} | {value} | {show(n)} | `{p.as_posix()}` | {code}")

    def table(self, code, source, labels, n, values, *, subset=None, prefix=""):
        x = read(source)
        x = x.loc[subset(x)] if subset else x
        if len(x) == 0:
            raise ValueError(f"No records in {source}")
        for d in x.to_dict("records"):
            key = " ".join([prefix] + [show(d[k]) for k in labels.split()]).strip()
            v = ", ".join(f"{k}={show(d[k])}" for k in values.split())
            self.row(key, v, d[n] if isinstance(n, str) else n, source, code)

    def corpus(self):
        p = self.table
        self.section("Study populations and geometry")
        grid = read("grid_overlap")
        self.row(
            "Generated geometries",
            f"main={grid.primary_D3.sum()}, Hong Kong={grid.hk_grid.sum()}, common={grid.shared.sum()}",
            int(grid.unique_units.sum()),
            "grid_overlap",
            "N2",
        )
        p(
            "N2",
            "grid_overlap",
            "area_m2",
            "unique_units",
            "primary_D3 hk_grid shared",
            prefix="Generated area",
        )
        if not self.untimed:
            p(
                "N2",
                "conversion_platforms",
                "system source",
                "units",
                "matched selected selected_matched area_mismatch hash_mismatch sample_changed screened screened_exclusions screened_masks_matching screened_polygon_matches",
                prefix="Independent conversion",
            )
        for f in ["corpus", "sample", "screen", "production", "hk"]:
            p("N2", "match_" + f, "source", "frozen", "matched rate", prefix=f)
        p(
            "N2",
            "archive_counts",
            "source",
            "n",
            "verified masks_equal included original_hash_reproduced",
            prefix="screened",
        )
        p(
            "A",
            "display/counts",
            "",
            "observed",
            "min median below20 at_least40 share40",
            prefix="Observed NIA",
        )
        p(
            "I",
            "display/site_cap",
            "site_size",
            "eligible",
            "sites selected unselected largest_site",
        )
        p("I", "selection", "source sample", "n", "median_area rooms one_room kitchen_dining")
        p(
            "H2/C2",
            "display/sample_allocation",
            "pop source band",
            "full",
            "h2 c2 population_weight",
        )
        if not self.untimed:
            self.section(
                "ResPlan augmentation labels",
                "Omit every provider-marked geometric variant as a secondary check. "
                "Membership counts are D2 only. Contrasts and area summaries use both observed sources. "
                "The window criterion uses D2. Unmarked records need not be unique homes.",
            )
            p("I", "d2_counts", "stage", "n", "augmented unmarked")
            p(
                "I/H2", "d2_contrasts", "cohort h contrast", "n",
                "sampled mean lo hi shift shift_lo shift_hi interpret cluster_seed_lo "
                "cluster_seed_hi cluster_gate cluster_seed_holm",
            )
            p(
                "I/D", "d2_area", "cohort h", "n",
                "static_full static_adequate identified median median_lower median_upper "
                "mean_lower a_S0 a_S1 a_S2 supported_S0 supported_S1 supported_S2",
            )
            p(
                "I/L", "d2_criterion", "cohort adjusted outcome", "compared",
                "eligible n_ge2 n_lt2 ge2 lt2 difference lo hi draws",
            )
            self.section(
                "Grouping similar ResPlan records",
                "Side 0 resamples records separately. Sides 128 and 64 resample connected "
                "components at the two raster resolutions. Only D2 grouping changes in the "
                "observed cluster checks. The bedroom diagnostic draws whole groups before "
                "forming the two sides of the criterion, even in the singleton control. "
                "Only draws retaining both sides in every required band count as valid. "
                "Intervals are withheld below 1,600 valid draws. These are sensitivity "
                "calculations, not site identifiers or new primary tests.",
            )
            p("I", "group_counts", "side", "n", "pairs links groups multiple linked marked_linked largest")
            p(
                "H2", "group_contrasts", "side h contrast", "n",
                "mean cluster_seed_lo cluster_seed_hi shift_lo shift_hi cluster_gate cluster_seed_holm",
            )
            p(
                "L", "group_criterion", "side adjusted outcome", "compared",
                "difference valid draws lo hi",
            )
        self.section(
            "Screening sensitivity",
            "All-fail shares use all selected observed plans. The repair scenario also counts each remaining screen failure as inadequate.",
        )
        p("I", "exclusion", "h strategy", "selected", "retained adequate lower")
        repairs = read("repair")
        assert len(repairs) == 123 and repairs.recovered.sum() == 5
        self.row(
            "Entrances",
            f"below 0.90 m={repairs.width.lt(0.90).sum()}, recovered={repairs.recovered.sum()}",
            len(repairs),
            "repair",
            "I2",
        )
        if not self.untimed:
            p(
                "I2",
                "display/entrance_recovery",
                "h strategy",
                "n_recovered",
                "mean_fci added_adequate n_evaluable adequate_evaluable n_selected lower_with_repair",
            )
        self.section(
            "Checks on the validator",
            "Each sampled arrangement represents one dwelling, schedule and strategy. No human rating is imputed. A rejected mutation counts as detected only with its intended flag.",
        )
        p("G", "mutations", "class metres", 1, "flag detected rejected fci")
        p(
            "G",
            "sample_mutations_summary",
            "test",
            "total",
            "eligible errors target_flag rejected detected additional",
        )
        p(
            "G",
            "vector_summary",
            "pop",
            "layouts",
            "slots layout_item_states states_with_positive_overhang empty_slots bodies body_pairs "
            "strip_body_pairs body_hits strip_hits outside_bodies partition_hits "
            "flagged_slots flagged_layouts max_outside_m2",
        )
        sample = read("expert_full")
        self.row(
            "Sampled arrangements",
            f"distinct dwellings={sample.unit_key.nunique()}, no human scores",
            len(sample),
            "expert_full",
            "G",
        )
        self.section(
            "Convergence with a bedroom criterion",
            "H3 on D2. The difference is the mean with at least two potential places minus the mean with fewer. Adjusted comparisons standardize over overlapping area bins. Both measures use the same plan geometry.",
        )
        p(
            "L",
            "bedroom_convergence",
            "rule adjusted outcome",
            "compared",
            "eligible groups n_ge2 n_lt2 ge2 lt2 difference lo hi supported draws",
        )

    def capacity(self):
        p = self.table
        self.section(
            "RQ1 · Full-sample paired means",
            "These are sampling intervals. Solver spread and its decision rule are reported separately.",
        )
        p("A/J", "display/totals", "pop h contrast", "n", "mean lo hi")
        p("J", "effects", "mode h contrast", 2109, "mean lo hi p holm")
        self.section(
            "RQ1 · Area bands and switching burden",
            "Bands are labeled by lower limit. The last band includes 50 m². TB is a modeled effort score. The rank correlations use the identified positive gains only.",
        )
        p(
            "A/K/L",
            "display/bands_ci",
            "pop band h",
            "n",
            "s0_mean gain lo hi full_s0 adequate_s0 adequate_s2 improved tb_mean tb_positive",
        )
        p("K", "burden", "h", "n", "mean rho", prefix="Identified TB")
        self.section(
            "RQ1 · Coverage shared by observed and generated plans",
            "The n column is the observed count in the shared 2 m² bin.",
        )
        p("B", "overlap", "h bin strategy", "observed", "shells median_obs median_shell ks")
        self.section(
            "RQ1 · Search and validation diagnostics",
            "CP-SAT status is distinct from attaining the service bound with no switching burden. A recorded optimization gap concerns the search objective. Repeated attempts are dependent.",
        )
        p(
            "H",
            "production_quality",
            "group strategy",
            "n",
            "optimal at_bound shared gaps q25 median q75 p95 maximum attempts invalid access_adjusted",
        )
        p(
            "H",
            "display/certified",
            "by group strategy",
            "n",
            "full at_bound_zero_burden cp_sat_optimal certified gaps gap_median gap_q75 gap_p95",
        )
        p(
            "H",
            "display/benchmark_summary",
            "method",
            "n",
            "n_valid mean median runtime_mean runtime_median n_tied_or_best n_below_best mean_deficit_all mean_deficit_if_below difference_vs_annealing",
        )
        stress = read("trials").query("extra == 0")
        assert len(stress) == 432
        for (cap, s), g in stress.groupby(["cap", "strategy"]):
            self.row(
                f"Early stress test {cap} s {s}",
                f"validated={int(g.valid.sum())}, optimal={int(g.status.eq('OPTIMAL').sum())}, mean={show(g.score.mean())}, median={show(g.score.median())}",
                len(g),
                "trials",
                "H",
            )
        self.section(
            "RQ1 · Accessibility and perturbations",
            "The older-adult rows use a separate schedule on the benchmark units. The all-unit rows count structural failures as zero. Changes in the sensitivity arms use their own matched baselines.",
        )
        p(
            "C",
            "older_detail",
            "strategy",
            "n",
            "structural passed fci_incl_zeros fci_if_pass tb_incl_zeros",
            prefix="Older adult",
        )
        p(
            "C",
            "display/older_by_source",
            "src subset strategy",
            "n",
            "reachable fci adequate",
            prefix="Older adult",
        )
        p(
            "C",
            "display/walkway",
            "h",
            "n",
            "reachable change_all change_reachable",
            prefix="Walking width",
        )
        p(
            "C/F",
            "display/sensitivity_arms",
            "sample household condition_id label",
            "n",
            "n_structural_zero change_adequate_S0 change_adequate_S2 change_mean_fci_S2 change_mean_form_effect change_mean_time_effect change_mean_total change_median_saving_m2 change_delta_point change_delta_status change_delta_lo change_delta_hi",
        )

    def timed(self):
        p = self.table
        self.section(
            "RQ1 · Repeated searches",
            "The full-sample mean must clear both conditions in the protocol. Its unit-plus-seed interval must exclude zero and its magnitude must exceed both absolute endpoints of the matched 4× minus 1× shift interval. The cluster-plus-seed summaries are an additional check.",
        )
        p(
            "H2",
            "h2",
            "pop h contrast",
            "n",
            "mean lo hi sampled shift shift_lo shift_hi interpret cluster_seed_lo cluster_seed_hi cluster_gate cluster_seed_p cluster_seed_holm",
        )
        self.section(
            "RQ1 · Seed variation and agreement",
            "The 2× and 4× shifts and the mean within-plan SD use the full cell proportions. The median SD, upper quantile, variable case counts and replication agreement describe the sampled plans. The signed comparison is rerun minus stored score.",
        )
        p(
            "H2",
            "h2",
            "pop h contrast",
            "sampled",
            "seed_vary seed_sd_mean seed_sd_median seed_sd_q95 mean_shift2",
        )
        p("H2", "h2_agreement", "pop h strategy", "n", "signed mae exact max_abs")
        p(
            "H2",
            "h2_quality",
            "strategy cap mult workers",
            "n",
            "valid optimal primary_bound gaps q25 median q75 p95 maximum",
        )
        self.section(
            "RQ1 · The same units across computing runs",
            "The archived layouts and all repeats are matched by unit. Rows marked repeat use the H2 dispatch limits. Rows marked limited use the smaller historical job pools. Standardized values use the production shares of the source and size cells. Other summaries are unweighted. Search status belongs to the target search and the accepted score can come from a different strategy after revalidation. A shift of zero can arise when no sampled unit shows an effect. These diagnostics do not alter the search rule.",
        )
        p(
            "H2 supplementary",
            "display/matched_scores",
            "pop h run mult seed metric",
            "n",
            "positive exact lower higher mean standardized mean_difference mean_absolute_difference",
            subset=lambda d: d.final,
        )
        p(
            "H2 supplementary",
            "display/matched_status",
            "pop h run mult seed budget strategy",
            "n",
            "timeout_incumbent at_time_limit at_round_limit incumbent_at_time_limit incumbent_early_round_limit incumbent_other primary_exit zero_iterations with_objective no_objective_timeout shared optimal median_seconds",
            subset=lambda d: d.final,
        )
        self.section(
            "RQ1 · Schedule perturbations",
            "Within each source population these are unweighted summaries of the replication subset. Base is the project seed at the production limit. Changes in the three adequate shares are differences in fractions. An unchanged schedule reuses its own baseline.",
        )
        p(
            "C2",
            "c2",
            "pop h scenario",
            "n",
            "changed base total change S0_base S0_rate S0_change S1_base S1_rate S1_change S2_base S2_rate S2_change",
        )

        p(
            "C2",
            "storage_diagnostics",
            "scenario",
            "first_attempts",
            "original_requirement corrected_requirement min_difference max_difference compatible",
            prefix="H4 initial numerical agreement",
        )
        initial = read("storage_correction")
        for label, z in initial.groupby("scenario"):
            count = z.initial_disposition.eq("score_mismatch").sum()
            self.row(
                f"H4 implementation check, {label}",
                f"initial score disagreements={count}, other attempts excluded={len(z) - count}, "
                f"rerun in twentieths={len(z)}",
                len(z),
                "storage_correction",
                "C2",
            )

    def area(self):
        p = self.table
        self.section(
            "RQ2 · Curve-referenced equivalent area",
            "The median and its refit and fixed intervals refer only to identified positive gains. Lower and upper medians use every pair. They bound an index and are separate from confidence intervals. The unbounded count is the number with no finite upper endpoint.",
        )
        p(
            "D",
            "display/area_intervals",
            "pop h",
            "n",
            "identified share median refit_valid refit_lo refit_hi fixed_lo fixed_hi median_lower median_upper mean_lower unbounded exact_zero",
        )
        p(
            "D",
            "results/expA_f1/analysis_p1/area_gain_summary",
            "pooling household",
            "n_units",
            "share_fully_functional_S0 n_fci_improved n_identified_positive_gains n_lower_support_limited_gains n_right_censored_gains",
            subset=lambda d: d.pooling.eq(d.reference_pooling)
            & d.method.eq("median_bin_cummax")
            & d.stratum.eq("overall"),
        )
        self.section(
            "RQ2 · Reference shape and bin width",
            "Widths are in m². The two isotonic fits take the first crossing for a capacity tie within 1e−12. See curves_initial.csv for the earlier calculation. In the resampling rows n counts successful draws. Refitting the curve can change which cases are identified.",
        )
        p(
            "D",
            "curves",
            "h method width",
            2109,
            "identified share conditional median_lower mean_lower",
        )
        p("D", "bootstrap", "h target", "valid", "lo hi")
        if not self.untimed:
            self.section(
                "RQ2 · Scaling the same dwelling",
                "Only observed plans with identified positive gains entered the scaling check. Differences are matched static increments minus curve-referenced gain. The 0.25 m² search precision concerns the final bracket. No match by +20 m² does not rule out an untested solution. Correlations and errors use matched cases only.",
            )
            p(
                "E2",
                "e2",
                "h",
                "n",
                "matched censored rho median_curve median_static median_signed mae median_abs within_1m2 within_2m2",
            )
        self.section(
            "RQ2 · Firth crossings and paired reductions",
            "For single rows the point is the 50% crossing of the fitted adequacy probability. For pairs it is the first crossing minus the second. The 95% interval uses the subset of supported bootstrap fits only when at least 80% of the 1,000 paired draws are supported. The Hong Kong grid uses the quality score.",
        )
        p(
            "F",
            "crossings_precision",
            "pop h tau left right",
            "n",
            "groups rate point supported draws valid lo hi status",
        )
        self.section(
            "RQ2 · Agreement of different criteria",
            "Cutoffs compare two constructs. The index does not adjudicate a legal or health standard. Comparators met by every member or by none are uninformative as discrimination tests.",
        )
        p(
            "F",
            "agreement",
            "pop h strategy tau cutoff",
            "n",
            "agreement below_and_adequate above_and_inadequate",
        )
        p(
            "F",
            "display/agreement_area_basis",
            "h strategy cutoff",
            "n",
            "agree below_ok above_not",
            prefix="Basis check",
        )

    def scenarios(self):
        p = self.table
        self.section(
            "RQ3 · Generated model units and furniture dimensions",
            "The design grid is unweighted. S2_kit in the component tables refers to the extra search of the standard catalogue. The compact and larger kits are separate arms. Each strategy groups 30 templates crossed with 13 integer areas.",
        )
        p("M2", "display/hk_kit_reuse", "h kit sample band", "n", "sizes catalogue_q kit_q delta_q catalogue_share kit_share delta_share")
        p("M2", "display/hk_strategy", "h strategy", "n", "adequate share fciq_mean no_penalty")
        p("M2", "display/hk_band", "h strategy band", "n", "adequate share fciq_mean no_penalty")
        p(
            "M2",
            "display/hk_area_m2",
            "h strategy area_m2",
            "n",
            "adequate share fciq_mean no_penalty",
        )
        self.section(
            "RQ3 · Original unpenalized fits and transfer",
            "The historical fits below are provided for traceability. Use the Firth table for the revised crossing estimates.",
        )
        p(
            "HK",
            "results/g3_review_k3/hk_scenario_summary",
            "household strategy",
            "n_shells",
            "adequate_share a_min a_min_status ci_lo ci_hi delta_a_min_vs_S0_m2 delta_ci_lo delta_ci_hi",
        )
        p(
            "K3",
            "display/training_transfer",
            "household cohort kit_id",
            "n_pairs",
            "mean_kit_fciq mean_catalogue_fciq mean_kit_minus_catalogue ci_lo ci_hi kit_better equal kit_worse kit_adequate catalogue_adequate",
        )
        self.section(
            "RQ3 · Fixed layouts under alternative weights",
            "The six penalty weights vary while the assignments stay fixed. Equal weights replicate the original quality scores. The 12 one-at-a-time settings and 100 Dirichlet vectors are alternative value judgments. In the paired rows n counts settings, with the same vector applied to both strategies.",
        )
        p(
            "M2",
            "m2_verified",
            "h strategy",
            "n",
            "max_abs_fci max_abs_fciq max_abs_tb",
            prefix="Archive",
        )
        p(
            "M2",
            "m2_agreement",
            "h strategy",
            "n",
            "mae signed equal frozen rerun",
            prefix="Equal weights",
        )
        p(
            "M2",
            "m2_ranges",
            "h strategy family",
            "n",
            "settings min_share max_share supported min_crossing max_crossing min_mean max_mean",
        )
        p(
            "M2",
            "display/m2_paired",
            "contrast family",
            "n",
            "supported area_min area_median area_max area_positive adeq_min adeq_max adeq_positive",
        )

    def checks(self):
        p = self.table
        self.section(
            "Related numerical comparisons",
            "Daytime unoccupied area in a room has a different denominator from the dwelling curve index. The reconstruction is approximate.",
        )
        p(
            "R",
            "results/expR/reproduction",
            "shell_id condition household strategy",
            1,
            "nia_m2 fci_validator tb free_activity_area_day_m2 gain_m2 gain_rel",
        )
        p(
            "R",
            "results/expR/generalization_summary",
            "population household scope",
            "n_units",
            "mean_gain_m2 median_gain_m2 median_gain_rel share_zero",
            subset=lambda x: x.scope.eq("overall"),
        )
        self.section(
            "Held-out prediction checks",
            "The denominator is the number evaluated for that target. Cases with a bound only are counted separately. Scores with no variation can have undefined rank correlation.",
        )
        p(
            "P",
            "display/model_performance",
            "test_set household target model",
            "n_evaluated",
            "n_bound_only n_bound_violations mae rmse r2 spearman roc_auc infer_ms_per_unit",
        )

    def build(self):
        self.corpus()
        self.capacity()
        if not self.untimed:
            self.timed()
        self.area()
        self.scenarios()
        self.checks()
        return "\n".join(self.lines).strip() + "\n"


def interpretation():
    """Write the scope and direction of each analysis, from the actual summaries."""
    data = read("h2")
    assert len(data) == 24 and data.interpret.dtype == bool
    decision = ((data.lo > 0) | (data.hi < 0)) & (
        data["mean"].abs() > data[["shift_lo", "shift_hi"]].abs().max(axis=1)
    )
    assert (decision == data.interpret).all()
    sentences = [
        "## Interpretation of the repeated analyses",
        "",
        "The observed and generated samples have different size distributions. A contrast that misses the search criterion remains a descriptive difference between stored layouts. Passing that criterion does not establish global optimality, behavioral adherence or a safe floor area.",
        "",
        "### H2 · Stability of the three contrasts",
        "",
        "Sample | Household | Total | Form | Time",
        "---|---|---|---|---",
    ]
    for pop in ["observed", "generated"]:
        for h, label in NAMES.items():
            q = data[data["pop"].eq(pop) & data.h.eq(h)].set_index("contrast")
            assert len(q) == 3 and q.index.is_unique
            assess = [
                "passes" if q.loc[k, "interpret"] else "unresolved"
                for k in ("total", "form", "time")
            ]
            sentences.append(" | ".join([pop, label, *assess]))
    extra = data.interpret.ne(data.cluster_gate)
    sentences += [
        "",
        f"Replacing unit draws with cluster draws while retaining the seed deviations changed {int(extra.sum())} of the {len(data)} decisions. The main rule uses the unit-plus-seed interval. The adjusted cluster tests cover the four observed totals. See `h2.csv`, `h2_seed.csv`, `h2_quality.csv` and `h2_agreement.csv`.",
    ]
    v = read("display/matched_scores")
    q = v[v.final & (v["pop"] == "observed") & (v.h == "H3") & (v.seed == v.seed.min())]
    m = q.pivot(index=["run", "mult"], columns="metric", values="standardized")
    sentences += [
        "",
        "### Matching the same plans",
        "",
        "The table follows the same 200 observed plans under the couple schedule with the project seed. The means use the source-by-area proportions of all 2,109 observed plans. They differ from the unweighted agreement measures and from the means measured directly on the full sample.",
        "",
        "Run | S0 | S1 | S2 | Total | Form | Time",
        "---|---:|---:|---:|---:|---:|---:",
    ]
    for (name, mult), row in m.iterrows():
        values = " | ".join(f"{row[k]:.5f}" for k in ("S0", "S1", "S2", "total", "form", "time"))
        sentences.append(f"{name.capitalize()} {mult}× | {values}")
    change = m.loc[("repeat", 4)] - m.loc[("repeat", 1)]
    g = v[v.final & (v["pop"] == "generated") & (v.metric == "time") & v.h.isin(["H1","H2"]) & (v.run != "limited")]
    assert len(g) == 12 and g.n.eq(40).all() and g.positive.eq(0).all()
    sentences += [
        "",
        f"The 4× minus 1× shift in the observed couple total ({change.total:+.5f}) arises because S0 changed by {change.S0:+.5f} while S2 changed by {change.S2:+.5f}. A narrow seed interval cannot account for that systematic change. Elapsed time is a resource limit and does not equalize work across machines or simultaneous jobs.",
        "",
        "For both single-person schedules on generated shells, the full-sample time contrast passes the numerical rule. The 40 sampled shells showed no positive time contrast in the archive or in any of the five planned H2 repeats. The zero shift is therefore uninformative about the stability of a positive contrast. See `display/matched_scores.csv` and `display/matched_status.csv` for both stages. All the matched comparisons are exploratory.",
    ]
    project_seed = int(v.seed.min())
    keys = ["run", "mult"]
    keys_status = [
        "n", "at_time_limit", "timeout_incumbent", "incumbent_at_time_limit",
        "incumbent_early_round_limit", "incumbent_other",
    ]
    states = read("display/matched_status")
    s = states[
        states.final & states["pop"].eq("observed") & states.h.eq("H3")
        & states.seed.eq(project_seed) & states.strategy.eq("S0")
    ].groupby(keys)[keys_status].sum()
    assert s.index.equals(m.index) and s.n.eq(200).all()
    assert s[keys_status[3:]].sum(axis=1).eq(s.timeout_incumbent).all()
    sentences += [
        "",
        "Static searches for the couple schedule, counted without weights across the same 200 observed plans. All rows refer to the F1 search. A search at its cap may produce a new layout. Conversely the raw label `TIMEOUT_WITH_INCUMBENT` also occurs when the iteration limit is reached first.",
        "",
        "Run | At clock limit, any status | Retained incumbent | Of these, at clock limit | Earlier 30th round | Other",
        "---|---:|---:|---:|---:|---:",
    ]
    for (name, mult), row in s.iterrows():
        values = " | ".join(str(int(row[k])) for k in keys_status[1:])
        sentences.append(f"{name.capitalize()} {mult}× | {values}")
    sentences += [
        "",
        "Elapsed time within 0.1 s of the cap or above counts as reaching the clock limit. When the same run also reached the 30th round it is counted in the clock column only. See the diagnostic tables for each size class, including earlier search stages.",
    ]
    if ("limited", 1) in m.index:
        params = v[v.final & v.seed.eq(project_seed) & v.mult.eq(1)]
        side = params.pivot(index=["pop", "h", "metric"], columns="run", values="standardized")
        assert side.shape == (48, 3) and not side.isna().any().any()
        assert set(side.columns) == {"archived", "repeat", "limited"}
        sentences += [
            "",
            "### Exploratory comparison at equal nominal time limits",
            "",
            "Archived refers to the original production scores. Repeat refers to the H2 experiment with up to 16 small or 64 large concurrent jobs. Limited uses the same revision host and reduces the pool sizes to 3 and 14, the production settings. All three columns use the project seed and the 1× cap, matched within each sample and standardized by source and area. The last column compares the two runs on the revision host.",
            "",
            "Sample | Schedule | Contrast | Archived | Repeat | Limited | Limited minus repeat",
            "---|---|---|---:|---:|---:|---:",
        ]
        for pop in ["observed", "generated"]:
            for h, label in NAMES.items():
                for metric in ("total", "form", "time"):
                    one = side.loc[(pop, h, metric)]
                    values = " | ".join(f"{one[k]:.5f}" for k in ("archived", "repeat", "limited"))
                    delta = one["limited"] - one["repeat"]
                    sentences.append(f"{pop} | {label} | {metric} | {values} | {delta:+.5f}")
        diff = m.loc[("limited", 1)] - m.loc[("repeat", 1)]
        singles = params[
            params["pop"].eq("generated") & params.metric.eq("time")
            & params.h.isin(["H1", "H2"]) & params.run.eq("limited")
        ].set_index("h")
        assert len(singles) == 2 and singles.n.eq(40).all()
        sentences += [
            "",
            f"In the observed couple subset, moving to smaller pools changed S0 by {diff.S0:+.5f}, S1 by {diff.S1:+.5f} and S2 by {diff.S2:+.5f}. The total changed by {diff.total:+.5f} and the time contrast by {diff.time:+.5f}.",
            "",
            f"In the additional run, {int(singles.at['H1', 'positive'])} of 40 sampled shells had a positive time contrast for the commuter and {int(singles.at['H2', 'positive'])} of 40 for the remote worker. The scheduled zero shifts therefore give little information about these two full-sample effects.",
            "",
            "The additional run was specified after examining the scheduled H2 results. One repeat at each pool size cannot isolate the effect of contention from other changes in host load or scheduling. No archived estimate, seed distribution, time comparison or decision was replaced. The raw additional records are in `pool_trials.csv.gz`.",
        ]
    schedules = read("c2").query("changed")
    assert len(schedules) == 50
    sentences += ["", "### C2 · Schedule changes", ""]
    for pop, g in schedules.groupby("pop", sort=False):
        large = g.iloc[g.change.abs().to_numpy().argmax()]
        row, strategy = g[["S0_change", "S1_change", "S2_change"]].abs().stack().idxmax()
        peak = g.loc[row]
        assert large.scenario == "night1.25" and peak.scenario == "storage1.5"
        p0, p1 = (100 * peak[strategy[:2] + "_" + x] for x in ("base", "rate"))
        sentences.append(
            f"Among the {int(large.n)} {pop} dwellings, extending the night by 25% gave the largest absolute change in the mean total contrast. "
            f"For the {NAMES[large.h]} schedule the mean went from {large.base:.5f} to {large.total:.5f} ({large.change:+.5f}). "
            f"The largest change in the adequate share occurred when storage demand rose by half. Under {strategy[:2]} for the {NAMES[peak.h]} schedule, "
            f"the share went from {p0:.2f}% to {p1:.2f}% ({100*peak[strategy]:+.2f} percentage points)."
        )
        sentences.append("")
    sentences.append(
        "Sensitivity to stipulated demands cannot calibrate the prevalence of a routine. The full comparison, including unchanged schedules, is in `c2.csv`."
    )
    sentences += ["", "### E2 · Same-plan area increments", ""]
    for v in read("e2").itertuples():
        rho = "undefined" if pd.isna(v.rho) else f"{v.rho:.3f}"
        line = f"For the {NAMES[v.h]} schedule, {v.matched} of {v.n} cases reached the target. The search found no match for the other {v.censored} with up to 20 m² of extra area."
        if v.matched:
            line += (
                f" Among matches, the rank correlation was {rho}. The median difference between the tested increment and the curve estimate "
                f"(increment minus estimate) was {v.median_signed:+.2f} m². The mean absolute difference was {v.mae:.2f} m² "
                f"and the median absolute difference was {v.median_abs:.2f} m². Only {int(v.within_2m2)} of the {v.matched} matched estimates differed by 2 m² or less."
            )
        sentences += [line, ""]
    sentences += [
        "The check compares a population index with a new search on resized geometry. Even a high rank correlation would not establish equality in square meters. Failed searches remain censored. See `e2.csv` and `e2_pairs.csv`.",
        "",
        "### I2 · Entrance sensitivity",
        "",
    ]
    r = read("repair")
    q = read("i2")
    d = 100 * (q.with_repair - q.lower)
    assert len(q) == 12 and (d >= -1e-9).all()
    sentences += [
        f"Of {len(r)} excluded plans, {r.width.lt(0.90).sum()} had the entrance widened and {int(r.recovered.sum())} passed the new screen. Across the twelve schedule and strategy combinations, retaining the newly evaluable plans raised the adequate share by {d.min():.2f} to {d.max():.2f} percentage points relative to counting all exclusions as failures. Genuine restrictions and geometric coding effects remain indistinguishable in many plans. See `repair.csv` and `i2.csv`.",
        "",
        "### M2 · Quality weights",
        "",
    ]
    x = read("display/m2_paired").query("family == 'draw'").set_index("contrast")
    sw, kit, com = [x.loc[name] for name in ("couple_switching", "couple_kit", "commuter_kit")]
    sentences += [
        f"For couples, switching lowered the fitted crossing in {int(sw.area_positive)} of {int(sw.supported)} supported Dirichlet comparisons, spanning {sw.area_min:.2f} to {sw.area_max:.2f} m². Against the extra catalogue search the larger couple kit lowered it in {int(kit.area_positive)} of {int(kit.supported)} supported settings, and the commuter kit lowered it in {int(com.area_positive)} of {int(com.supported)}. The results depend on the component weights. They describe rescoring of the same assignments. See `m2_ranges.csv` and `display/m2_paired.csv`."
    ]
    reuse = read("display/hk_kit_reuse")
    assert len(reuse) == 16
    sentences += ["", "### Exploratory check of reused kit geometries", "",
        "The reduced grid excludes the 30 units used to select kits and the 15 generated transfer units. Each size receives equal weight. Both series compare each kit with the catalogue given the same additional search budget. Positive differences favor the kit. The remaining units reuse template families. See `display/hk_kit_reuse.csv`.", "",
        "Schedule | Area (m²) | Full n | Reduced n | Score difference, full | Reduced | Adequate share difference (pp), full | Reduced",
        "---|---:|---:|---:|---:|---:|---:|---:",
    ]
    for h, items in reuse.groupby("h"):
        for band, frame in items.groupby("band", sort=False):
            full, reduced = [frame[frame["sample"].eq(kind)].iloc[0] for kind in ("full", "omit_45")]
            sentences.append(
                f"{NAMES[h]} | {band.replace('-', '–')} | {full.n} | {reduced.n} | "
                f"{full.delta_q:+.5f} | {reduced.delta_q:+.5f} | {100*full.delta_share:+.2f} | {100*reduced.delta_share:+.2f}"
            )
    sentences += ["", "Adequate share differences are expressed in percentage points (pp). The larger couple kit has a lower mean score but a higher adequate share over the full 8–20 m² range under both selections."]
    return "\n".join(sentences).strip() + "\n"


def write(args):
    if args.untimed and not args.out:
        raise ValueError("Choose an explicit private --out for the interim index")
    dest = args.out or ROOT / "SUMMARY_FOR_WRITING.md"
    if args.untimed and dest.resolve().is_relative_to(Path.cwd().resolve()):
        raise ValueError("The interim index belongs outside the release tree")
    dest.parent.mkdir(parents=True, exist_ok=True)
    book = Index(args.untimed)
    text = book.build()
    if not args.untimed:
        summary = interpretation()
        text += "\n" + summary
        if args.out is None:
            report = Path("reports/R1_INTERPRETATION.md")
            report.write_text(
                re.sub(r"^#", "", summary, flags=re.MULTILINE), encoding="utf8", newline="\n"
            )
    assert not re.search(r"(?i)\b(nan|inf|pending|todo)\b", text)
    counts = [line for line in text.splitlines() if " | " in line]
    dest.write_text(text, encoding="utf8", newline="\n")
    print(len(book.sources), "evidence tables,", len(counts), "index lines")


if __name__ == "__main__":
    parser = prepare_cli(__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--untimed", action="store_true")
    args = parser.parse_args()
    start_run(args, "18_writing")
    if not args.dry_run:
        write(args)
