"""Compare independent corpus conversions with the original analysis roster.

Use one or more directories produced by 03_build_corpus.py --manifest-only.
Inputs remain private. The outputs contain counts and discrepancies on opaque keys.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from fea.io import prepare_cli, start_run

FIELDS = [
    "source", "group_id", "nia_m2", "furnishable_area_m2", "n_rooms",
    "exclude_reason", "include", "geometry_hash", "in_expA_sample",
]


def compare(frozen, candidate, meta):
    """Check every key and available comparison field, retaining failures."""
    a = frozen.set_index("unit_key")
    b = candidate.set_index("unit_key")
    if not a.index.is_unique or not b.index.is_unique:
        raise ValueError("Duplicate source key")
    if set(a.index) != set(b.index):
        raise ValueError("Source roster changed")
    b = b.loc[a.index]
    if len(b) != meta["n"] or int(b.in_expA_sample.sum()) != meta["selected"]:
        raise ValueError("Conversion counts differ from the run metadata")
    if not b.config_hash.eq(meta["config_hash"]).all():
        raise ValueError("Conversion configuration differs from its metadata")
    ok = pd.DataFrame(index=a.index)
    for k in FIELDS:
        if k.endswith("_m2"):
            ok[k] = np.isclose(a[k], b[k], rtol=0, atol=1e-6, equal_nan=True)
        else:
            ok[k] = a[k].eq(b[k]).fillna(False) | (a[k].isna() & b[k].isna())
    matches = ok.all(axis=1)
    rows = []
    for src, part in a.groupby("source"):
        ids = part.index
        sampled = part.in_expA_sample
        has_hash = part.geometry_hash.notna()
        rows.append(dict(
            system=meta["system"], source=src, units=len(ids),
            matched=int(matches.loc[ids].sum()),
            selected=int(sampled.sum()), selected_matched=int((sampled & matches.loc[ids]).sum()),
            area_mismatch=int((~ok.loc[ids, "nia_m2"]).sum()),
            furnishable_mismatch=int((~ok.loc[ids, "furnishable_area_m2"]).sum()),
            hashes_available=int(has_hash.sum()),
            hash_mismatch=int((~ok.loc[ids, "geometry_hash"]).sum()),
            sample_changed=int((~ok.loc[ids, "in_expA_sample"]).sum()),
            **{k: meta[k] for k in ["python", "numpy", "pandas", "shapely", "geos",
                                   "conversion_code_hash", "config_hash"]},
        ))
    failures = []
    for k in a.index[~matches]:
        failures.append(dict(
            system=meta["system"], unit_key=k, selected=a.at[k, "in_expA_sample"],
            fields="|".join(z for z in FIELDS if not ok.at[k, z]),
            frozen_nia_m2=a.at[k, "nia_m2"], rebuilt_nia_m2=b.at[k, "nia_m2"],
            nia_difference_m2=b.at[k, "nia_m2"] - a.at[k, "nia_m2"],
            frozen_exclusion=a.at[k, "exclude_reason"], rebuilt_exclusion=b.at[k, "exclude_reason"],
            config_hash=meta["config_hash"],
        ))
    return rows, failures


def screen_counts(ledger, check, selected, digest):
    """Require the same selected keys, empty-screen decisions and all raster layers."""
    base = ledger.sort_values("unit_key").reset_index(drop=True)
    result = check.sort_values("unit_key").reset_index(drop=True)
    if set(base.unit_key) != selected or set(result.unit_key) != selected:
        raise ValueError("Screening sample differs from the manifest")
    if not base.unit_key.is_unique or not result.unit_key.is_unique:
        raise ValueError("Duplicate screening keys")
    if not result.matched.eq(True).all() or not result.config_hash.eq(digest).all():
        raise ValueError("Unverified screening record")
    for column in ("unit_key", "source", "reason", "matched", "raster_sha256", "config_hash"):
        if not base[column].equals(result[column]):
            raise ValueError(f"Disagreement in screen ledger field {column}")
    return {
        name: dict(
            screened=len(frame),
            screened_exclusions=int(frame.reason.ne("evaluable").sum()),
            screened_masks_matching=len(frame),
            screened_polygon_matches=int(frame.polygon_match.eq(True).sum()),
        )
        for name, frame in result.groupby("source")
    }


def run(paths, out, digest, screens=False):
    """Report all builds separately. Never combine the best matches across systems."""
    def load(root):
        return pd.read_csv(root / "corpus_units.csv", low_memory=False, float_precision="round_trip")

    frozen = load(Path("results/corpus"))
    rows, exceptions = [], []
    for root in paths:
        folder = root / "results/corpus"
        meta = json.loads((folder / "conversion.json").read_text(encoding="utf8"))
        if meta["config_hash"] != digest:
            raise ValueError("Rebuild differs from the specified analysis configuration")
        converted = load(folder)
        counts, failures = compare(frozen, converted, meta)
        if screens:
            checks = screen_counts(
                pd.read_csv("results/r1/raster_checks.csv"),
                pd.read_csv(folder / "cache_screens.csv"),
                set(converted.loc[converted.in_expA_sample, "unit_key"]),
                digest,
            )
            for item in counts:
                item.update(checks[item["source"]])
                if item["screened"] != item["selected"]:
                    raise ValueError("Inconsistent number of screened units")
        rows.extend(counts)
        exceptions.extend(failures)
    summary = pd.DataFrame(rows)
    if summary.conversion_code_hash.nunique() != 1:
        raise ValueError("Source conversion code differs across builds")
    headers = [
        "system", "unit_key", "selected", "fields", "frozen_nia_m2", "rebuilt_nia_m2",
        "nia_difference_m2", "frozen_exclusion", "rebuilt_exclusion", "config_hash",
    ]
    out.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out / "conversion_platforms.csv", index=False)
    pd.DataFrame(exceptions, columns=headers).to_csv(out / "conversion_exceptions.csv", index=False)
    print(summary.iloc[:, :11].to_string(index=False))


if __name__ == "__main__":
    parser = prepare_cli(__doc__)
    parser.add_argument("build", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--screens", action="store_true",
        help="Also check the full sample from 18_r1_inputs.py --from-cache on each platform",
    )
    args = parser.parse_args()
    _, digest, _ = start_run(args, "22_portability")
    if not args.dry_run:
        run(args.build, args.out, digest, args.screens)
