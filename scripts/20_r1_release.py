"""Build the compact, case-level S1 Dataset outside the analysis tree.

Usage: python scripts/20_r1_release.py --out /path/to/new/S1_dataset.zip
The input list is explicit. Administrative material and original plan or
product archives are excluded. Derived example geometry is included.
"""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import zipfile

import r1_panels

R = Path("results")
RULES = {
    "corpus/corpus_units.csv": "unit_key source group_id nia_m2 n_rooms has_kitchen_dining include in_expA_sample",
    "expA_f1/solutions.csv": "unit_key source nia_m2 household strategy fci_validator tb validator_pass status solve_time_s at_proved_bound main_original_fci",
    "ablations/cases.csv": "unit_key source nia_m2 household strategy ablation value sample fci_validator tb validator_pass structural_unreachable budget_s solver_workers resolution_m anchor_stride_m",
    "g3/area_summary.csv": "pooling reference_pooling household stratum area_bin_lo area_bin_hi n_units all_pair_median_delta_ea_lower_m2 all_pair_median_delta_ea_upper_m2 all_pair_median_delta_ea_lower_pct_nia all_pair_median_delta_ea_upper_pct_nia",
    "ablations/summary.csv": "ablation value sample household adequate_S0 adequate_S2 mean_fci_S2 mean_form_effect mean_time_effect median_saving_m2 n_identified_positive change_median_saving_m2 paired_mean_fci_S2_change",
    "g3_review_k3/hk_scenario_summary.csv": "household strategy adequate_share a_min",
    "r1/trials.csv": "unit_key household strategy seed cap extra valid score status",
    "expB/algorithms.csv": "unit_key household source nia_m2 algorithm valid strategy fci_validator tb runtime_s budget_group",
    "expR/bridge.csv": "unit_key household source nia_m2 gain_m2 reference_pooling delta_ea_m2 delta_ea_lower_bound_m2 delta_gain_identified delta_gain_lower_bound_only reference_scope",
    "expR/generalization.csv": "unit_key household source nia_m2 gain_m2",
}
HK = (
    "unit_key household strategy fci fciq tb validator_pass area_m2 nia_m2 shape kit_id"
)
RULES["g3_review/hong_kong/cases.csv"] = HK
RULES["g3_review_k3/hk_kit_cases.csv"] = HK
INPUTS = """
    expA_f1/sample.csv expA_f1/original_config_snapshot.json expA_f1/config_snapshot.json expA_f1/run.json
    expA_f1/analysis/layout_selection.csv expA_f1/analysis/layout_audit.csv
    corpus/counts.csv corpus/exclusion_reasons.csv corpus/expA_sample.csv corpus/sample_units.json
    scenario_hk/frozen_shells.csv
    furniture/abo_dimension_check.csv furniture/abo_type_statistics.csv
    expC/metrics.csv expC/predictions.csv expC/splits.csv
    expK/candidate_kits.json expK/active_shell_sets.csv
    expR/reproduction.csv expR/source_values.csv expR/generalization_summary.csv
    g3_review_k3/kit.yaml g3_review_k3/release_manifest.json
    g3_review_k3/paired_cases.csv g3_review_k3/paired_effects.csv g3_review_k3/training_best.csv
    r1/allocation.csv r1/repair.csv r1/production_diagnostics.csv.gz r1/m2_slots.csv.gz
    r1/bedroom_dimensions.csv r1/night_credit.csv r1/match_corpus.csv r1/match_sample.csv
    r1/match_screen.csv r1/match_production.csv r1/match_hk.csv r1/archive_counts.csv r1/rescreen.csv r1/rescreen_archive.csv r1/archive_geometry.csv r1/raster_checks.csv
    r1/expert_full.csv r1/sample_mutations.csv r1/sample_mutations_summary.csv r1/sample_placements.json.gz
    r1/production_quality.csv r1/older_detail.csv r1/vector_zones.csv
""".split()
SCALARS = """bands overlap selection exclusion older crossings agreement effects curves bootstrap
    burden weights mutations crossings_precision m2 m2_agreement m2_ranges bedroom_cohort
    bedroom_convergence generated_grids grid_overlap vector_slots vector_summary""".split()
TIMED = (
    "h2_quality h2_seed h2_agreement h2 c2 e2_pairs e2 i2 storage_diagnostics d2_counts d2_area d2_contrasts d2_criterion "
    "group_counts group_contrasts group_criterion".split()
)
CODE = """06_revision 12_make_figures 17_r1_stats 17_r1_trials 17_r1_mutate 18_r1_hk 18_r1_weights
    18_r1_inputs 18_r1_inference 18_r1_precision 19_r1_summaries 19_r1_criterion 19_r1_supplement 19_r1_tables
    19_r1_diagrams 19_r1_display 19_r1_plates 20_r1_geometry 20_r1_reference 20_r1_support 21_r1_timed 23_r1_matched 24_r1_concurrency 25_r1_vector 26_r1_provenance 27_r1_groups r1_panels r1_production r1_release_run""".split()


def select(path, columns):
    """Project fields without passing numbers through a floating-point parser."""
    dst = io.StringIO(newline="")
    keys = columns.split()
    csv.field_size_limit(32 * 1024 * 1024)
    with path.open("r", encoding="utf-8-sig", newline="") as src:
        data = csv.reader(src)
        header = next(data)
        pos = [header.index(name) for name in keys]
        out = csv.writer(dst, lineterminator="\n")
        out.writerow(keys)
        for row in data:
            if not row:
                continue
            # Selection analyses need all eligible, deduplicated units. Frozen
            # counts of the complete source population accompany these records.
            if (
                path.name == "corpus_units.csv"
                and row[header.index("include")] != "True"
            ):
                continue
            if path.name == "trials.csv" and row[header.index("extra")] != "0":
                continue
            out.writerow([row[i] for i in pos])
    return dst.getvalue().encode("utf8")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def source_views():
    """The 20 saved views used by the two illustration plates."""
    for strategy in ["S0", "S2"]:
        for slot in ["night", "day", "dinner"]:
            for area in [18, 30]:
                yield f"stills/showcase_{area}_{strategy}_{slot}.png"
            yield f"polish/showcase_10_{strategy}_{slot}_cutaway.png"
        yield f"polish/showcase_30_{strategy}_day_detail.png"


def external_checksums():
    """Identify the full-resolution Blender views used to produce the display panels."""
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["path", "bytes", "sha256"])
    names = sorted(set(source_views()))
    assert len(names) == 20
    for name in names:
        path = R / "renders3d" / name
        writer.writerow([name, path.stat().st_size, digest(path.read_bytes())])
    return stream.getvalue().encode("utf8")


def source_guide(guide: bytes, source_commit: str | None) -> bytes:
    """Specify the exact analysis version for archives created from a known revision."""
    if source_commit is None:
        return guide
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise ValueError("Supply the full analysis commit identifier")
    root = b"https://github.com/Casey-sketch-cyber/research"
    if guide.count(root + b")") != 1:
        raise ValueError("The replay guide must contain one study repository link")
    return guide.replace(
        root + b")", root + b"/tree/" + source_commit.encode("ascii") + b")"
    )


def release(out: Path, interim: bool = False, source_commit: str | None = None) -> None:
    guide = source_guide(Path("docs/r1_dataset/README.md").read_bytes(), source_commit)
    if not interim and not (R / "r1/pool_trials.csv.gz").is_file():
        raise FileNotFoundError("The complete release requires the 960 supplementary trials")
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(exist_ok=True, parents=True)
    data = {}
    manifest = []

    def add(dest, role, content=None):
        dest = Path(dest).as_posix()
        if dest in data:
            raise ValueError(dest)
        b = Path(dest).read_bytes() if content is None else content
        data[dest] = b
        manifest.append(dict(path=dest, role=role, bytes=len(b), sha256=digest(b)))

    for pattern in ["config/*.yaml", "src/fea/**/*.py", "scripts/phase*.py"]:
        for p in sorted(Path(".").glob(pattern)):
            if p.name == "lit_search.yaml":
                continue
            add(p, "program")
    for name in CODE:
        add(f"scripts/{name}.py", "program")
    for name in ["candidates", "metrics_validator", "r1_vector"]:
        add(f"tests/test_{name}.py", "program")
    for name in INPUTS:
        add(R / name, "input")
    # The D3 shell generator uses the measured opening dimensions from D1.
    add("reports/schemas/D1_opening_dimensions.json", "input")
    for p in sorted((R / "expA_f1/analysis/layouts/showcase").glob("*.json")):
        add(p, "input")
    for name, columns in RULES.items():
        add(R / name, "input", select(R / name, columns))
    for name in SCALARS:
        add(R / "r1" / (name + ".csv"), "recompute")
    for p in sorted((R / "r1/display").glob("*.csv")):
        if interim and p.name in {"entrance_recovery.csv", "matched_scores.csv", "matched_status.csv"}:
            continue
        add(p, "recompute")
    if not interim:
        for filename in (
            "trials2.csv.gz",
            "pool_trials.csv.gz",
            "matched_archive.csv.gz",
            "storage_correction.csv",
            "conversion_platforms.csv",
            "conversion_exceptions.csv",
            "d2_augmented_keys.csv",
            "group_rasters.csv",
            "group_links.csv",
        ):
            add(R / "r1" / filename, "input")
        for name in TIMED:
            add(R / "r1" / (name + ".csv"), "recompute")
    add("reproduce.py", "readme", Path("scripts/20_r1_replay.py").read_bytes())
    add("README.md", "readme", guide)
    for name in [
        "DATA_DICTIONARY.md",
        "DATA_TERMS.md",
        "requirements.txt",
        "tested-versions.txt",
    ]:
        add(name, "readme", (Path("docs/r1_dataset") / name).read_bytes())
    add("LICENSE", "readme")
    add("VIEW_CHECKSUMS.csv", "input", external_checksums())
    for member, payload in r1_panels.package(R / "renders3d", source_views()):
        add(member, "input", payload)
    record = dict(
        format=2,
        source_commit=source_commit,
        timed_trials=not interim,
        primary_layouts=31428,
        cases=10476,
        retained=2619,
        article_figures=[1, 2, 3, 4, 5, 6, 7],
        embedded_panels=20,
        panels_for=["Fig 3", "S2 Fig"],
        trial_jobs=0 if interim else 7440,
        supplemental_jobs=0 if interim else 960,
    )
    add("release.json", "readme", (json.dumps(record, indent=2) + "\n").encode())
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(manifest[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(sorted(manifest, key=lambda r: r["path"]))
    data["FILE_CHECKSUMS.csv"] = stream.getvalue().encode()
    with zipfile.ZipFile(
        out, mode="x", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as z:
        for name, b in sorted(data.items()):
            entry = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, b, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and len(z.namelist()) == len(data)
        print(
            out.name,
            "members",
            len(data),
            "bytes",
            out.stat().st_size,
            "sha256",
            digest(out.read_bytes()),
        )
        print(
            "Largest compressed entries:",
            [
                (a.filename, a.compress_size)
                for a in sorted(z.infolist(), key=lambda f: -f.compress_size)[:5]
            ],
        )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--interim",
        action="store_true",
        help="Test packaging before the timed records exist",
    )
    p.add_argument("--dry-run", action="store_true")
    p.add_argument(
        "--source-commit", help="Full Git commit ID of the input analysis archive"
    )
    from r1_release_run import options

    a = options(p, "20_r1_release")
    if not a.dry_run:
        release(a.out, a.interim, a.source_commit)
