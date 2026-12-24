"""Recover fixed, checksum-matched HK layouts and audit saved production diagnostics."""

from base64 import b64decode, b64encode
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import gzip
import json
import tarfile

import numpy as np
import pandas as pd
from tqdm import tqdm

from fea.config import config_hash
from fea.geometry.raster import rasterize
from fea.geometry.unit import Unit
from fea.io import prepare_cli, start_run, write_json
from phase11_kit_design import kit_configuration
from phase11_kit_validator import quality_metrics
from r1_production import new, schedule, settings
from copy import deepcopy

hk = import_module("18_r1_hk")
out = Path("results/r1")


def cases():
    """All released HK scores, including the differently named kit comparisons."""
    data = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ],
        ignore_index=True,
    )
    data["layout_id"] = data.layout_sha256.fillna(data.source_layout_sha256)
    assert data.layout_id.nunique() == len(data) == 5070
    assert not data.duplicated(["unit_key", "household", "strategy"]).any()
    return data


def diagnostic(layout, reference):
    """Use raw search diagnostics only for their original, explicitly limited scope."""
    info = layout["solver"]
    assert layout["validator"]["pass"] and reference.validator_pass
    assert (layout["config_hash"], layout["code_hash"]) == (
        reference.config_hash,
        reference.code_hash,
    )
    assert info["status"] == reference.status
    assert abs(layout["fci"] - reference.fci_validator) < 1e-8
    assert abs(layout["tb"] - reference.tb) < 1e-8
    obj, bound = info.get("objective"), info.get("bound")
    raw_gap = None if obj is None or bound is None else abs(bound - obj) / max(1, abs(obj))
    trace = [x for x in info.get("trace", []) if "validator_violations" in x]
    return dict(
        unit_key=layout["unit_key"],
        household=layout["household"],
        strategy=layout["strategy"],
        group=reference.budget_group,
        status=info["status"],
        objective=obj,
        bound=bound,
        gap=raw_gap,
        fci=layout["fci"],
        burden=layout["tb"],
        primary_upper=info["primary_upper_bound"],
        at_bound=abs(layout["fci"] - info.get("primary_upper_bound", -1)) < 1e-8
        and layout["tb"] == 0,
        shared=bool(info.get("shared_from_strategy")),
        attempts=len(trace),
        invalid=sum(bool(x["validator_violations"]) for x in trace),
        access_adjusted=sum(x["reachability_failures"] > 0 for x in trace),
        config_hash=layout["config_hash"],
    )


def collect(root, paths, digest):
    """Read unmodified bytes from source tar archives without extracting any paths."""
    ref = pd.read_csv("results/expA_f1/solutions.csv", low_memory=False)
    lookup = {
        ("expA" if x.household[:2] in ("H1", "H2") else "expA_f1", x.layout_file): x
        for x in ref.itertuples()
    }
    assert len(lookup) == len(ref) == 31428
    need = set(cases().layout_id)
    found, diagnostics = {}, []
    sample = ref.sort_values(["unit_key", "household", "strategy"]).copy()
    sample["pop"] = np.where(sample.source == "D3", "generated", "observed")
    sample["band"] = pd.cut(
        sample.nia_m2.round(6), [8, 20, 30, 40, 51], right=False, labels=[8, 20, 30, 40]
    ).astype(int)
    # One random case per populated source-class × household × strategy × band.
    draw = (
        sample.groupby(["pop", "household", "strategy", "band"], sort=True)
        .sample(n=1, random_state=new["seed"])
        .sample(frac=1, random_state=new["seed"])
    )
    draw = draw[["unit_key", "household", "strategy", "layout_file", "pop", "band"]].copy()
    draw.insert(0, "sheet", np.arange(1, len(draw) + 1))
    selected = set(draw.layout_file)
    for path in paths:
        with tarfile.open(path, "r|*") as archive:
            for m in archive:
                parts = Path(m.name).parts
                if not m.isfile() or not m.name.endswith(".json") or len(parts) < 4:
                    continue
                origin = parts[2]
                if origin in ("expA", "expA_f1") and "shared" not in parts:
                    continue
                data = archive.extractfile(m).read()
                key = sha256(data).hexdigest()
                if key in need:
                    found[key] = b64encode(data).decode("ascii")
                if (origin, parts[-1]) in lookup and "shared" in parts:
                    row = lookup.pop((origin, parts[-1]))
                    layout = json.loads(data)
                    assert (layout["unit_key"], layout["household"], layout["strategy"]) == (
                        row.unit_key,
                        row.household,
                        row.strategy,
                    )
                    diagnostics.append(diagnostic(layout, row))
                    if row.layout_file in selected:
                        write_json(root / "expert_original" / row.layout_file, layout)
    assert set(found) == need and not lookup, (len(found), len(lookup))
    with gzip.GzipFile(root / "hk_original.json.gz", "wb", mtime=0) as stream:
        stream.write(json.dumps(found, sort_keys=True, separators=(",", ":")).encode())
    draw.assign(config_hash=digest).to_csv(out / "expert_full.csv", index=False)
    df = pd.DataFrame(diagnostics).sort_values(["unit_key", "household", "strategy"])
    df.to_csv(
        out / "production_diagnostics.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    summary = []
    for s, g in df.groupby("strategy"):
        for label, a in [("all", g), *list(g.groupby("group"))]:
            gaps = a.gap.dropna()
            summary.append(
                dict(
                    strategy=s,
                    group=label,
                    n=len(a),
                    optimal=a.status.eq("OPTIMAL").sum(),
                    at_bound=a.at_bound.sum(),
                    shared=a.shared.sum(),
                    gaps=len(gaps),
                    median=gaps.median(),
                    q25=gaps.quantile(0.25),
                    q75=gaps.quantile(0.75),
                    p95=gaps.quantile(0.95),
                    maximum=gaps.max(),
                    attempts=a.attempts.sum(),
                    invalid=a.invalid.sum(),
                    access_adjusted=a.access_adjusted.sum(),
                    config_hash=digest,
                )
            )
    pd.DataFrame(summary).to_csv(out / "production_quality.csv", index=False)
    proof = (
        df.groupby("strategy")
        .agg(
            n=("status", "size"),
            primary_bound=("at_bound", "mean"),
            optimal=("status", lambda z: (z == "OPTIMAL").mean()),
        )
        .reset_index()
    )
    proof.assign(config_hash=digest).to_csv(out / "proof.csv", index=False)
    older = pd.read_csv("results/ablations/cases.csv")
    older = older.loc[older.household.str.startswith("H5")].copy()
    assert (older.structural_unreachable == ~older.validator_pass).all()
    assert older.loc[older.structural_unreachable, "fci_validator"].eq(0).all()
    assert older.groupby("unit_key").validator_pass.nunique().eq(1).all()
    older["if_pass"] = older.fci_validator.where(older.validator_pass)
    detail = (
        older.groupby("strategy")
        .agg(
            n=("unit_key", "nunique"),
            structural=("structural_unreachable", "sum"),
            passed=("validator_pass", "sum"),
            fci_incl_zeros=("fci_validator", "mean"),
            fci_if_pass=("if_pass", "mean"),
            tb_incl_zeros=("tb", "mean"),
        )
        .reset_index()
    )
    detail.assign(config_hash=digest).to_csv(out / "older_detail.csv", index=False)
    print("HK matched:", len(found), "production records:", len(df), "expert draw:", len(draw))


def score_group(args):
    root, unit_key, name, records = args
    unit = Unit.from_dict(
        json.loads((root / "hk" / (unit_key.replace(":", "_") + ".json")).read_text())
    )
    base = deepcopy(new)
    arm = settings(unit.interior.area)
    base["solver"].update(time_limit_s=arm["time_limit_s"], num_workers=arm["num_workers"])
    base["raster"]["anchor_stride_m"] = arm["anchor_stride_m"]
    household = schedule(base, name, "base")
    r = base["raster"]
    grid = rasterize(
        unit, r["resolution_m"], base["furniture"]["meta"]["walking_width"], r["source_gap_close_m"]
    )
    rows, checks = [], []
    for case, payload in records:
        raw = b64decode(payload, validate=True)
        assert sha256(raw).hexdigest() == case["layout_id"]
        layout = json.loads(raw)
        strategy = case["strategy"]
        c = base
        if case["kit_id"] not in (None, "catalogue"):
            selected = next(x for x in hk.kits[name] if x["kit_id"] == case["kit_id"])
            c, _ = kit_configuration(base, name, selected)
        assert layout["unit_key"] == unit_key and layout["household"] == name
        assert layout["strategy"] == strategy.split("_")[0]
        assert abs(case["nia_m2"] - unit.interior.area) < 1e-6
        source = "source_" if strategy in ("S0", "S1", "S2") else ""
        for prop in ("config_hash", "code_hash"):
            assert layout[prop] == case[source + prop]
        if not source:
            assert config_hash(c) == case["config_hash"]
        _, q = hk.losses(c)
        result = quality_metrics(layout, grid, c, household, q)
        assert result["pass"] and case["validator_pass"]
        diff = {k: abs(result[k] - case[k]) for k in ("fci", "fciq", "tb")}
        assert max(diff.values()) < 1e-8, (unit_key, name, strategy, diff)
        checks.append((name[:2], strategy, *diff.values()))
        rows.extend(hk.components(layout, c, household, grid, strategy))
    path = root / "logs/hk2" / (unit_key.replace(":", "_") + "_" + name + ".json")
    write_json(path, rows)
    return checks


def score(root, cores, digest):
    with gzip.open(root / "hk_original.json.gz", "rt") as f:
        payload = json.load(f)
    groups = []
    for (k, h), group in cases().groupby(["unit_key", "household"]):
        rows = group.astype(object).where(pd.notna(group), None).to_dict("records")
        groups.append((root, k, h, [(row, payload[row["layout_id"]]) for row in rows]))
    assert len(groups) == 1170
    with ProcessPoolExecutor(max_workers=cores) as pool:
        checks = [
            r
            for check in tqdm(pool.map(score_group, groups, chunksize=4), total=len(groups))
            for r in check
        ]
    df = pd.DataFrame(checks, columns=["h", "strategy", "fci", "fciq", "tb"])
    assert len(df) == 5070
    summary = (
        df.groupby(["h", "strategy"])
        .agg(
            n=("fci", "size"),
            max_abs_fci=("fci", "max"),
            max_abs_fciq=("fciq", "max"),
            max_abs_tb=("tb", "max"),
        )
        .reset_index()
    )
    (root / "logs").mkdir(parents=True, exist_ok=True)
    summary.assign(config_hash=digest).to_csv(root / "logs/m2_verified.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = prepare_cli(__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("mode", choices=["collect", "score"])
    parser.add_argument("--archives", type=Path, nargs="+")
    parser.add_argument("--cores", type=int, default=1)
    args = parser.parse_args()
    _, digest, _ = start_run(args, "18_archive")
    if not args.dry_run:
        if args.mode == "collect":
            collect(args.root, args.archives, digest)
        else:
            score(args.root, args.cores, digest)
