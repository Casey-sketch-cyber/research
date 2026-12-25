"""Freeze matched allocations, screen entrance perturbations, emit private jobs."""

from dataclasses import replace
from pathlib import Path
import json
import numpy as np
import pandas as pd
from shapely import affinity
from tqdm import tqdm
from fea.io import prepare_cli, start_run, write_json
from fea.geometry.unit import Unit
from phase07_evaluability import evaluate_empty
from r1_production import seed, settings, trial, schedule, new

out = Path("results/r1")


def allocation(frame, n):
    """Shuffle within cells and take one per cell per round."""
    x = frame.sample(frac=1, random_state=seed).copy()
    x["rank"] = x.groupby(["source", "band"]).cumcount()
    return x.sort_values(["rank", "source", "band"]).head(n)


def repair(u):
    d = u.entrance
    rect = d.minimum_rotated_rectangle
    edges = np.diff(np.asarray(rect.exterior.coords), axis=0)
    widths = np.linalg.norm(edges, axis=1)
    width = widths.max()
    if width >= 0.9:
        return u, width
    theta = np.degrees(np.arctan2(*edges[widths.argmax()][::-1]))
    center = rect.centroid
    widened = affinity.rotate(
        affinity.scale(affinity.rotate(d, -theta, origin=center), xfact=0.9 / width, origin=center),
        theta,
        origin=center,
    )
    doors = [x for x in u.doors if not x.equals(d) and x.intersection(d).area < 0.99 * d.area]
    return (
        replace(u, entrance=widened, doors=doors + [widened], walls=u.walls.difference(widened)),
        width,
    )


def main(root, digest, archive=False, public=False):
    """Prepare the allocation from either the recorded or verified public masks."""
    if public:
        screen = pd.read_csv(root / "verified_public.csv")
        expected = pd.read_csv(out / "raster_checks.csv")
        columns = ["unit_key", "source", "matched", "reason", "raster_sha256", "config_hash"]
        pd.testing.assert_frame_equal(screen[columns], expected[columns])
        # I2 job identifiers follow the historical corpus order. The digest
        # manifest, by contrast, is sorted by unit key for portable comparison.
        key_order = pd.read_csv(out / "rescreen_archive.csv").unit_key
        assert key_order.is_unique and set(key_order) == set(screen.unit_key)
        screen = screen.set_index("unit_key").loc[key_order].reset_index()
    else:
        screen = pd.read_csv(out / ("rescreen_archive.csv" if archive else "rescreen.csv"))
    if archive or public:
        assert screen.matched.all() and len(screen) == 2742
    keys = set(screen[screen.matched].unit_key)
    x = pd.read_csv("results/expA_f1/analysis_p1/paired_equivalent_area.csv")
    x = x[
        x.pooling.isin(["real_plans", "D3"])
        & (x.reference_pooling == x.pooling)
        & (x.method == "median_bin_cummax")
        & x.unit_key.isin(keys)
    ].copy()
    x["band"] = pd.cut(
        x.nia_m2.round(6), [8, 20, 30, 40, 51], right=False, labels=[8, 20, 30, 40]
    ).astype(int)
    households = sorted(x.household.unique())
    assert len(households) == 4
    jobs = []

    def add(k, h, area, kind, **kw):
        jobs.append(
            dict(
                unit_key=k,
                household=h,
                nia_m2=area,
                kind=kind,
                workers=settings(area)["num_workers"],
                **kw,
            )
        )

    for pop, n, m in [("real_plans", 200, 80), ("D3", 40, 20)]:
        y = x[x.pooling == pop].drop_duplicates("unit_key")
        sample = allocation(y, n)
        assert len(sample) == n and set(zip(y.source, y.band)) == set(
            zip(sample.source, sample.band)
        )
        for i, r in enumerate(sample.itertuples()):
            for h in households:
                for z, mult in [(seed, 1), (seed + 1, 1), (seed + 2, 1), (seed, 2), (seed, 4)]:
                    add(r.unit_key, h, r.nia_m2, "H", z=z, mult=mult, band=r.band, in_c=i < m)
                if i < m:
                    base = schedule(new, h, "base")
                    for label, other in trial._variants(base):
                        if other != base:
                            add(r.unit_key, h, r.nia_m2, "C", label=label)
    for h, g in x[
        x.identified_positive_area_gain
        & (x.source != "D3")
        & x.household.str.startswith(("H3", "H4"))
    ].groupby("household"):
        for r in g.sample(min(60, len(g)), random_state=seed).itertuples():
            add(r.unit_key, h, r.nia_m2, "E", target=r.S2, index=r.delta_ea_m2)
    rows = []
    for r in tqdm(screen[screen.reason != "evaluable"].itertuples()):
        if not r.matched:
            continue
        path = r.unit_key.replace(":", "_") + ".json"
        u = Unit.from_dict(json.loads((root / "verified" / path).read_text()))
        v, width = repair(u)
        check = evaluate_empty(v)
        rows.append(
            dict(
                unit_key=u.unit_key,
                source=u.source,
                width=width,
                original=r.reason,
                after=check["reason"],
                recovered=check["evaluable"],
                config_hash=digest,
            )
        )
        if check["evaluable"]:
            write_json(root / "repaired" / path, v.to_dict())
            for h in households:
                add(u.unit_key, h, v.interior.area, "I")
    destination = root if public else out
    pd.DataFrame(rows).to_csv(destination / "repair.csv", index=False)
    for i, j in enumerate(jobs):
        j.update(id=i, config_hash=digest)
    if public:
        # Numeric CSV values are round-tripped before job IDs are accepted.
        reference = pd.read_csv(
            out / "allocation.csv", float_precision="round_trip", low_memory=False
        )
        pd.testing.assert_frame_equal(
            pd.DataFrame(jobs), reference, check_dtype=False, check_exact=True
        )
    pd.DataFrame(jobs).to_csv(destination / "allocation.csv", index=False)
    write_json(root / "jobs.json", jobs)
    print(pd.DataFrame(jobs).groupby(["kind", "workers"]).size())


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    source = p.add_mutually_exclusive_group()
    source.add_argument(
        "--public", action="store_true", help="Use a public rebuild verified by 18_r1_inputs"
    )
    source.add_argument(
        "--archive", action="store_true", help="Use independently verified original geometry"
    )
    a = p.parse_args()
    _, digest, _ = start_run(a, "18_sample")
    if not a.dry_run:
        main(a.root, digest, a.archive, a.public)
