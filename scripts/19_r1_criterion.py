"""Exploratory convergence with externally specified bedroom dimensions.

Uses the source's bedroom polygons, which are merged with other furnishable
spaces before optimization. The room rule is adapted from Ozer and Jacoby
(2022), Figs 2-3, doi:10.1080/09613218.2022.2070452. No claims of occupant
validation or compliance follow from this comparison.
"""

from __future__ import annotations

from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile
import json
import tarfile

import numpy as np
import pandas as pd
from shapely.geometry.base import BaseGeometry
from tqdm import tqdm

from fea.data.archives import read_geometry_pickle
from fea.data.d1_swiss import opaque_id
from fea.data.d2_resplan import from_plan
from fea.geometry.normalize import normalize
from fea.geometry.unit import parts
from fea.io import prepare_cli, start_run

D2_HASH = "f718de8865e51bbe93b49b584798e3c536ed6b4b8a5d32f01b56812f389aeb46"
DOUBLE = ((2.6, 3.1), (2.4, 3.2), (2.2, 3.6))
SINGLE = ((1.9, 1.9), (1.6, 2.5))
OUTCOMES = ["S0", "S1", "S2", "S0_sleep"]
OUT = Path("results/r1")


def bedspaces(short: float, long: float, compact: float) -> int:
    """Apply the dimensional part of the rule with strict side thresholds."""
    if compact < 0.4:
        return 0
    if any(short > w and long > d for w, d in DOUBLE):
        return 2
    return int(any(short > w and long > d for w, d in SINGLE))


def bedrooms(path: Path, selected: pd.Series) -> pd.DataFrame:
    """Derive dimensions from labelled raw polygons before the study's room union."""
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != D2_HASH:
            raise ValueError("Expected the pinned public D2 archive")
    with ZipFile(path) as z:
        (member,) = [x for x in z.namelist() if Path(x).name == "ResPlan.pkl"]
        with z.open(member) as f:
            data = read_geometry_pickle(f)
    rows = []
    found = set()
    for plan in tqdm(data, desc="D2 bedroom components"):
        k = "D2:" + opaque_id(plan["id"])
        if k not in selected:
            continue
        assert k not in found
        unit = normalize(from_plan(plan))
        assert abs(unit.interior.area - selected[k]) <= 1e-6
        found.add(k)
        scale = unit.meta["scale_m_per_source_unit"]
        window = plan.get("window")
        valid_window = isinstance(window, BaseGeometry) and not window.is_empty
        g = plan.get("bedroom")
        if isinstance(g, BaseGeometry):
            for i, room in enumerate(parts(g), 1):
                if room.area <= 0:
                    continue
                x0, y0, x1, y1 = room.bounds
                short, long = sorted([(x1 - x0) * scale, (y1 - y0) * scale])
                gap = room.distance(window) * scale if valid_window else np.nan
                rows.append(
                    dict(
                        unit_key=k,
                        component=i,
                        short_m=short,
                        long_m=long,
                        compactness=room.area / ((x1 - x0) * (y1 - y0)),
                        window_gap_m=gap,
                    )
                )
    assert found == set(selected.index)
    return pd.DataFrame(rows).sort_values(["unit_key", "component"])


def sleep_credit(archive: Path, frame: pd.DataFrame) -> pd.DataFrame:
    """Read the validated normal and guest-night credits on each original S0 case."""
    lookup = {r.layout_file: r for r in frame[frame.strategy == "S0"].itertuples()}
    assert len(lookup) == 873
    rows = []
    with tarfile.open(archive, mode="r|*") as source:
        for member in source:
            p = Path(member.name)
            if not member.isfile() or p.name not in lookup or len(p.parts) < 4:
                continue
            if p.parts[2] != "expA_f1" or "shared" not in p.parts:
                continue
            x = json.loads(source.extractfile(member).read())
            ref = lookup.pop(p.name)
            assert (
                x["unit_key"] == ref.unit_key
                and x["household"] == ref.household
                and x["strategy"] == "S0"
            )
            assert x["config_hash"] == ref.config_hash and x["code_hash"] == ref.code_hash
            v = x["validator"]
            assert v["pass"] and abs(v["fci"] - ref.fci_validator) < 1e-8
            scores = [v["credits"][k + ":night:0"] for k in ("normal", "guests")]
            assert set(scores) <= {0, 1}
            rows.append(dict(unit_key=ref.unit_key, normal=scores[0], guests=scores[1]))
    assert not lookup
    return pd.DataFrame(rows).sort_values("unit_key")


def trials(frame: pd.DataFrame, rooms: pd.DataFrame, night: pd.DataFrame) -> pd.DataFrame:
    """Keep all cohort units and make absence of a room label explicit."""
    dims = rooms.copy()
    assert not dims.duplicated(["unit_key", "component"]).any()
    dims["size_only"] = [bedspaces(r.short_m, r.long_m, r.compactness) for r in dims.itertuples()]
    dims["windowed"] = dims.size_only.where(dims.window_gap_m <= 0.1, 0)
    counts = dims.groupby("unit_key").agg(
        n_rooms=("component", "size"),
        dimension_only=("size_only", "sum"),
        places=("windowed", "sum"),
    )
    base = frame.pivot(
        index=["unit_key", "nia_m2"], columns="strategy", values="fci_validator"
    ).reset_index()
    b = base.merge(counts, how="left", on="unit_key", validate="1:1").merge(
        night[["unit_key", "normal", "guests"]], on="unit_key", validate="1:1"
    )
    assert len(b) == 873 and set(counts.index) <= set(b.unit_key)
    b["S0_sleep"] = b[["normal", "guests"]].min(axis=1)
    b["band"] = np.floor(b.nia_m2 / 2).astype(int) * 2
    for k in ["n_rooms", "dimension_only", "places"]:
        b[k] = b[k].fillna(0).astype(int)
    return b


def compare(
    x: pd.DataFrame, method: str, adjusted: bool, rng: np.random.Generator, reps: int = 2000
) -> list[dict]:
    """Contrast groups over shared area support without splitting paired outcomes."""
    cells = []
    for band, t in (x.groupby("band") if adjusted else [("all", x)]):
        if t.two.nunique() == 2:
            cells.append(t)
    n = sum(map(len, cells))
    n1 = sum(int(t.two.sum()) for t in cells)
    y = np.full((2, reps + 1, len(OUTCOMES)), 0.0 if n else np.nan)
    for t in cells:
        for side, g in t.groupby("two", sort=True):
            a = g[OUTCOMES].to_numpy(float)
            idx = rng.integers(len(a), size=(reps, len(a)))
            draws = np.vstack([a.mean(axis=0), a[idx].mean(axis=1)])
            y[int(side)] += draws * (len(t) / n)
    diff = y[1] - y[0]
    ci = np.quantile(diff[1:], [0.025, 0.975], axis=0)
    return [
        dict(
            rule=method,
            adjusted=adjusted,
            outcome=k,
            eligible=len(x),
            compared=n,
            groups=len(cells),
            n_ge2=n1,
            n_lt2=n - n1,
            ge2=y[1, 0, j],
            lt2=y[0, 0, j],
            difference=diff[0, j],
            lo=ci[0, j],
            hi=ci[1, j],
            supported=bool(n),
            draws=reps,
        )
        for j, k in enumerate(OUTCOMES)
    ]


def main(args, seed: int, digest: str) -> None:
    """Create or reuse scalar measurements and repeat the paired comparisons."""
    sol = pd.read_csv(
        "results/expA_f1/solutions.csv", low_memory=False, float_precision="round_trip"
    )
    sol = sol[(sol.source == "D2") & sol.household.str.startswith("H3")]
    assert len(sol) == 873 * 3 and sol.validator_pass.all()
    units = sol.drop_duplicates("unit_key").set_index("unit_key").nia_m2
    if args.source:
        bedrooms(args.source, units).assign(config_hash=digest).to_csv(
            OUT / "bedroom_dimensions.csv", index=False
        )
    if args.archive:
        sleep_credit(args.archive, sol).assign(config_hash=digest).to_csv(
            OUT / "night_credit.csv", index=False
        )
    dims = pd.read_csv(OUT / "bedroom_dimensions.csv", float_precision="round_trip")
    night = pd.read_csv(OUT / "night_credit.csv", float_precision="round_trip")
    b = trials(sol, dims, night)
    rng = np.random.default_rng(seed)
    rows = []
    for name, df, k in [
        ("window", b[b.n_rooms > 0], "places"),
        ("dimensions", b[b.n_rooms > 0], "dimension_only"),
        ("all", b, "places"),
    ]:
        x = df.assign(two=df[k] >= 2)
        # If every plan has a room label the sensitivity is exactly the same
        # cohort. Reuse its draws rather than introduce Monte Carlo differences.
        if name == "all" and b.n_rooms.gt(0).all():
            rows.extend([dict(row, rule="all") for row in rows if row["rule"] == "window"])
            continue
        for adjust in [False, True]:
            rows.extend(compare(x, name, adjust, rng))
    data = pd.DataFrame(rows)
    b.assign(config_hash=digest).to_csv(OUT / "bedroom_cohort.csv", index=False)
    data.assign(config_hash=digest).to_csv(OUT / "bedroom_convergence.csv", index=False)
    print(data[data.outcome == "S0"].round(5).to_string(index=False))


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("--source", type=Path, help="Pinned ResPlan zip to re-extract dimensions")
    p.add_argument("--archive", type=Path, help="Original case cache to re-extract sleep credit")
    a = p.parse_args()
    config, digest, _ = start_run(a, "19_criterion")
    if not a.dry_run:
        main(a, config["seed"], digest)
