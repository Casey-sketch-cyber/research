"""Inside the extracted dataset, run python reproduce.py --out reproduced.

This program reads the scalar case records and generates new tables, chart
inputs and print figures. It does not connect to a service or run new searches.
The output path must be new. Run with --verify-only to check the manifests.
"""

from __future__ import annotations

from argparse import ArgumentParser
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parent


def sha(path: Path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory():
    file = ROOT / "FILE_CHECKSUMS.csv"
    rows = list(csv.DictReader(file.open(encoding="utf8", newline="")))
    assert len({r["path"] for r in rows}) == len(rows)
    for line in rows:
        p = (ROOT / line["path"]).resolve()
        if ROOT not in p.parents or not p.is_file() or sha(p) != line["sha256"]:
            raise ValueError(f"File missing or changed: {line['path']}")
    print("Verified", len(rows), "archive members", flush=True)
    return rows


def checked_views(source):
    """Check the 20 optional full-resolution inputs against their archived digests."""
    source = source.resolve()
    with (ROOT / "VIEW_CHECKSUMS.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 20 or len({row["path"] for row in rows}) != 20:
        raise ValueError("Incomplete view manifest")
    checked = {}
    for row in rows:
        name = row["path"]
        p = (source / name).resolve()
        if (
            source not in p.parents
            or not p.is_file()
            or p.suffix != ".png"
            or p.stat().st_size != int(row["bytes"])
            or sha(p) != row["sha256"]
        ):
            raise ValueError(f"Illustration missing or changed: {name}")
        checked[name] = p
    print("Verified", len(checked), "original Blender views", flush=True)
    return checked


def compare_tables(directory, rows, quick):
    """Compare recomputed values, tolerating only floating point and provenance hashes."""
    import pandas as pd

    comparisons = {}
    for r in rows:
        if r["role"] != "recompute" or (
            quick
            and Path(r["path"]).name
            not in {
                "training_transfer.csv",
                "model_performance.csv",
                "sample_allocation.csv",
                "site_cap.csv",
                "entrance_recovery.csv",
                "matched_scores.csv",
                "matched_status.csv",
            }
        ):
            continue
        path = r["path"]
        if not path.endswith(".csv"):
            continue
        ref = pd.read_csv(ROOT / path, low_memory=False)
        calc = pd.read_csv(directory / path, low_memory=False)
        # Some tools have independent implementation and configuration digests.
        ref = ref.drop(columns="config_hash", errors="ignore")
        calc = calc.drop(columns="config_hash", errors="ignore")
        pd.testing.assert_frame_equal(
            ref, calc, rtol=1e-9, atol=1e-8, check_exact=False, check_dtype=False
        )
        comparisons[path] = len(calc)
    return comparisons


def run(args):
    if not __debug__:
        raise ValueError("Do not use optimized Python, which removes integrity checks")
    rows = inventory()
    cfg = ROOT / "config/project.yaml"
    if args.config and args.config.read_bytes().replace(
        b"\r\n", b"\n"
    ) != cfg.read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError(
            "The input records are bound to the archived study configuration"
        )
    if args.cores < 1:
        raise ValueError("Use at least one core")
    metadata = json.loads((ROOT / "release.json").read_text(encoding="utf8"))
    if not metadata["timed_trials"]:
        print("INTERIM verification only. Timed-trial results are not included.")
    if metadata.get("embedded_panels") != 20:
        raise ValueError("The compact release must contain all 20 panel inputs")
    views = checked_views(args.views) if args.views is not None else {}
    if args.verify_only:
        return
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    runroot = out / "analysis"
    for r in rows:
        path = r["path"]
        if r["role"] not in (
            ["input", "program", "recompute"] if args.quick else ["input", "program"]
        ):
            continue
        destination = runroot / path
        destination.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / path, destination)
    if not args.no_plots:
        for name, source in views.items():
            pic = runroot / "results" / "renders3d" / name
            pic.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(source, pic)
    temp = runroot / ".tmp"
    temp.mkdir(exist_ok=True)
    for name in ["logs", "results/r1", "results/r1/display"]:
        (runroot / name).mkdir(exist_ok=True, parents=True)
    env = dict(os.environ)
    paths = [str(runroot / "src"), str(runroot / "scripts"), str(runroot / "tests")]
    # Python packages installed to an explicit target can be supplied without
    # adding the original repository or its result directories to sys.path.
    if env.get("REPLAY_SITE_PACKAGES"):
        paths.append(env["REPLAY_SITE_PACKAGES"])
    env.update(
        TEMP=str(temp),
        TMP=str(temp),
        TMPDIR=str(temp),
        PYTHONPATH=os.pathsep.join(paths),
        MPLCONFIGDIR=str(temp / "matplotlib"),
        XDG_CACHE_HOME=str(temp / "cache"),
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        MPLBACKEND="Agg",
        PYTHONIOENCODING="utf-8",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        NUMEXPR_NUM_THREADS="1",
    )
    times = {}

    def script(name, *params):
        cmd = [sys.executable, "-B", "scripts/" + name + ".py", *map(str, params)]
        t = perf_counter()
        print("Running", name, flush=True)
        log = runroot / "logs" / (name + ".log")
        with log.open("w", encoding="utf8") as f:
            res = subprocess.run(
                cmd, stdout=f, stderr=subprocess.STDOUT, env=env, cwd=runroot
            )
        if res.returncode:
            print(
                log.read_text(encoding="utf8", errors="replace")[-2400:],
                file=sys.stderr,
            )
            raise RuntimeError(
                f"Reconstruction stopped. Inspect analysis/logs/{log.name}"
            )
        times[name] = round(perf_counter() - t, 2)

    if not args.no_plots and not views:
        script("r1_panels")
    script("20_r1_reference", "--out", "results/expA_f1/analysis_p1")
    if not args.quick:
        script("20_r1_geometry", "--geometry", out / "generated", "--cores", args.cores)
        script("17_r1_stats")
        script("17_r1_mutate")
        script("25_r1_vector", "--summaries-only")
        script("18_r1_precision", "--cores", args.cores)
        script("18_r1_weights", ".", "--summaries-only")
        if metadata["timed_trials"]:
            script("18_r1_inference", ".", "--summaries-only")
        script("19_r1_criterion")
        script("19_r1_summaries")
        script("19_r1_supplement")
        if metadata["timed_trials"]:
            script("26_r1_provenance", "--summaries-only")
            script("27_r1_groups", "--summaries-only")
    aux = [] if metadata["timed_trials"] else ["--omit-trials"]
    script("19_r1_tables", "--out", out / "tables", *aux)
    script("20_r1_support", "--out", out / "tables")
    if metadata["timed_trials"]:
        pool = ["--pool"] if metadata.get("supplemental_jobs", 0) else []
        script("23_r1_matched", *pool)
        optional = [] if args.no_plots else ["--art", out / "supporting"]
        script("21_r1_timed", "--out", out / "tables", *optional)
    if not args.no_plots:
        script("19_r1_display", "--out", out / "figures")
        script(
            "19_r1_diagrams",
            "--out",
            out / "figures",
            "--select",
            "123",
        )
        script(
            "19_r1_plates",
            "--out",
            out / "supporting",
            "--select",
            "1234567",
        )
    ver = compare_tables(runroot, rows, args.quick)
    record = dict(
        seconds=times,
        checked_csv_rows=ver,
        verified_views=len(views),
        restored_panels=20 if not args.no_plots and not views else 0,
        generated_files={},
    )
    if not args.quick:
        geometries = sorted((out / "generated").glob("*.json"))
        assert len(geometries) == 570
        record["generated_geometries"] = {p.name: sha(p) for p in geometries}
    for name in ["tables", "figures", "supporting"]:
        for p in sorted((out / name).glob("*")):
            if p.suffix in (".md", ".tif", ".csv", ".pdf"):
                record["generated_files"][p.relative_to(out).as_posix()] = sha(p)
    (out / "reproduction.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf8"
    )
    print(
        "Rebuilt",
        len(record["generated_files"]),
        "files and checked",
        len(ver),
        "scalar tables.",
    )
    print("Elapsed seconds by step", times)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("reproduced"))
    p.add_argument(
        "--config", type=Path, help="Check an external copy of the study configuration"
    )
    p.add_argument("--cores", type=int, default=4)
    p.add_argument(
        "--quick",
        action="store_true",
        help="Use supplied estimates for the display pass",
    )
    p.add_argument("--verify-only", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-plots", action="store_true")
    p.add_argument(
        "--views",
        type=Path,
        help="Optionally reproject the original Blender renders instead of restoring the included panels",
    )
    a = p.parse_args()
    if not a.dry_run:
        run(a)
