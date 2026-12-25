"""Stage an independent project-seed 1× repeat with the historical dispatch limits.

Use --prepare to copy verified inputs into a new empty run directory. Use the
unchanged driver with --cores 14 --workers 4 1 --kinds H, then use --collect.
These records remain separate from the scheduled H2 inference.
"""

from __future__ import annotations
from argparse import ArgumentParser
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import shutil

import pandas as pd
from tqdm import tqdm

from r1_release_run import options
from r1_production import seed

R = Path("results/r1")


def subset(jobs: list[dict]) -> list[dict]:
    """Select by allocation metadata only, retaining the original identifiers and order."""
    selected = [j for j in jobs if j["kind"] == "H" and j["mult"] == 1 and j["z"] == seed]
    assert len(selected) == 960 == len({j["id"] for j in selected})
    data = pd.DataFrame(selected)
    assert data.household.nunique() == 4 and data.unit_key.nunique() == 240
    assert (pd.crosstab(data.unit_key, data.household) == 1).all().all()
    assert data.workers.value_counts().to_dict() == {1: 836, 4: 124}
    return selected


def allocation_matches(data: bytes) -> bool:
    """Allow the original CRLF file and its byte-identical LF rendering."""
    expected = "88b262c386a8a2cee73732fd2c3b0d619f9ed051476d93f45b2dd742f0b7bb70"
    return sha256(data.replace(b"\r\n", b"\n")).hexdigest() == expected


def prepare(source: Path, out: Path) -> None:
    """Copy only the verified inputs and selected allocation. Never read a cached score."""
    p = source / "jobs.json"
    if not allocation_matches(p.read_bytes()):
        raise ValueError("Unexpected allocation. Check the original job manifest before dispatch.")
    choices = subset(json.loads(p.read_text(encoding="utf8")))
    out.mkdir(parents=True, exist_ok=False)
    (out / "cache").mkdir()
    (out / "verified").mkdir()
    for uid in tqdm(sorted({j["unit_key"] for j in choices}), desc="Verified input copies"):
        filename = uid.replace(":", "_") + ".json"
        a = source / "verified" / filename
        b = out / "verified" / filename
        assert json.loads(a.read_text(encoding="utf8"))["unit_key"] == uid
        shutil.copyfile(a, b)
        assert a.read_bytes() == b.read_bytes()
    dest = out / "jobs.json"
    dest.write_text(
        json.dumps(choices, sort_keys=True, separators=(",", ":")), encoding="utf8", newline="\n"
    )
    print("Staged", len(choices), "jobs", sha256(dest.read_bytes()).hexdigest())


def collect(root: Path) -> None:
    """Verify identities, scores, run settings and complete solve sequences before export."""
    check_rows = import_module("18_r1_inference").check_rows
    alloc = pd.read_csv(R / "allocation.csv", float_precision="round_trip", low_memory=False)
    planned = alloc[(alloc.kind == "H") & (alloc.z == seed) & (alloc.mult == 1)]
    jobs = json.loads((root / "jobs.json").read_text(encoding="utf8"))
    assert subset(jobs) == jobs
    pd.testing.assert_frame_equal(
        pd.DataFrame(jobs),
        planned.dropna(axis=1, how="all").reset_index(drop=True),
        check_like=True,
        check_dtype=False,
        check_exact=True,
    )
    names = {str(j["id"]) + ".json" for j in jobs}
    assert {p.name for p in (root / "cache").glob("*.json")} == names
    rows = []
    for j in tqdm(jobs, desc="Additional runs"):
        obj = json.loads((root / "cache" / (str(j["id"]) + ".json")).read_text())
        check_rows(j, obj)
        for row in obj["rows"]:
            rows.append(
                {
                    **j,
                    **row,
                    "allocation_hash": j["config_hash"],
                    "final": row["stage"] == obj["rows"][-1]["stage"],
                }
            )
    data = pd.DataFrame(rows)
    assert len(data) == 4320 and data.final.sum() == 2880 and data.storage_scale.eq(10).all()
    base = pd.read_csv(R / "trials2.csv.gz", float_precision="round_trip", low_memory=False)
    base = base[(base.kind == "H") & (base.seed == seed) & (base.mult == 1)]
    validate(data, base)
    data.to_csv(R / "pool_trials.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print("Validated", len(data), "records with", int(data.final.sum()), "retained stage results")


def validate(data: pd.DataFrame, base: pd.DataFrame) -> None:
    """A pool change cannot alter a job's inputs or the two-stage configuration."""
    cols = "id unit_key household nia_m2 kind workers z mult band in_c config_hash strategy stage seed scenario cap allocation_hash storage_scale final".split()
    keys = ["id", "stage", "strategy"]
    assert (
        len(data) == len(base) == 4320 and data.validated.all() and not data.duplicated(keys).any()
    )
    for df in (data, base):
        assert df.score.between(-1e-9, 1 + 1e-9).all()
        assert df.time_s.gt(0).all() and df.reach_iterations.between(0, 30).all()
    pd.testing.assert_frame_equal(
        data[cols].sort_values(keys).reset_index(drop=True),
        base[cols].sort_values(keys).reset_index(drop=True),
        check_dtype=False,
        check_exact=True,
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--prepare", type=Path, metavar="VERIFIED_RUN")
    op.add_argument("--collect", action="store_true")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = options(parser, "24_r1_concurrency")
    if not args.dry_run:
        if args.prepare is not None:
            prepare(args.prepare, args.directory)
        else:
            collect(args.directory)
