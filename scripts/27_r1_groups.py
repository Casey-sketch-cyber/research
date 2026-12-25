"""Assess D2 geometric dependence, without changing any primary estimate.

The published ResPlan overlap threshold and eight transformations motivate
this diagnostic. Label layers, resolutions and normalization are specified
here. Membership is a geometric proxy, not a property or site identifier.
"""

from __future__ import annotations

import argparse
import hashlib
from importlib import import_module
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
from shapely import intersects_xy, prepare

from r1_release_run import options

h2 = import_module("18_r1_inference")
bed = import_module("19_r1_criterion")
provenance = import_module("26_r1_provenance")
read = provenance.read
R = Path("results/r1")
ARCHIVE_SHA = "f718de8865e51bbe93b49b584798e3c536ed6b4b8a5d32f01b56812f389aeb46"
SIDES = (128, 64)
LAYERS = (
    "balcony",
    "bathroom",
    "bedroom",
    "door",
    "garden",
    "parking",
    "pool",
    "wall",
    "window",
    "front_door",
    "kitchen",
    "living",
    "storage",
    "stair",
)
EDGE = ["side", "key_a", "key_b", "intersection", "union", "transform"]


def raster(plan, side):
    """Test cell centers on independent polygon layers, preserving aspect ratio."""
    active = [
        (k, plan[name])
        for k, name in enumerate(LAYERS)
        if plan.get(name) is not None and not plan[name].is_empty
    ]
    if not active:
        raise ValueError("Source plan has no labeled geometry")
    bounds = np.array([geom.bounds for _, geom in active])
    low = bounds[:, :2].min(axis=0)
    high = bounds[:, 2:].max(axis=0)
    extent = max(high - low)
    if not np.isfinite(extent) or extent <= 0:
        raise ValueError("Empty or nonfinite extent")
    origin = (low + high) / 2
    z = ((np.arange(side) + 0.5) / side - 0.5) * extent
    x = z[None, :] + origin[0]
    y = z[:, None] + origin[1]
    mask = np.zeros((len(LAYERS), side, side), dtype=bool)
    for k, geom in active:
        prepare(geom)
        mask[k] = intersects_xy(geom, x, y)
    if not mask.any():
        raise ValueError("Empty label raster")
    return mask


def orientations(a):
    """Axes are label, y and x. Order resolves ties, with no effect on similarity."""
    for start in (a, a[:, :, ::-1]):
        for n in range(4):
            yield np.rot90(start, n, axes=(1, 2))


def packed(mask):
    return np.packbits(mask, bitorder="little").tobytes()


def encode(masks, side):
    """Keep packed bit sets and 4 by 4 tile counts, not raw plans."""
    rows = []
    chunks = []
    blocks = []
    for key, mask in masks:
        assert (
            mask.shape == (len(LAYERS), side, side)
            and mask.dtype == bool
            and mask.any()
        )
        b = packed(mask)
        chunks.append(b)
        rows.append(
            dict(
                side=side,
                unit_key=key,
                memberships=int(mask.sum()),
                raster_sha256=hashlib.sha256(b).hexdigest(),
            )
        )
        blocks.append(
            mask.reshape(len(LAYERS), 4, side // 4, 4, side // 4).sum(
                axis=(2, 4), dtype=np.int32
            )
        )
    meta = pd.DataFrame(rows)
    assert meta.unit_key.is_unique and meta.unit_key.is_monotonic_increasing
    return meta, chunks, np.stack(blocks)


def scan(masks, side):
    """Evaluate every pair or prove that it cannot reach the similarity cutoff.

    If I is the joint count of common foreground memberships and T is the
    sum of foreground counts, I/(T-I) >= 0.9 iff 19 I >= 9 T. Within any
    label, or label and tile, I cannot exceed the smaller of its two counts.
    """
    df, buf, tiles = encode(masks, side)
    totals = df.memberships.to_numpy(np.int64)
    labels = tiles.sum(axis=(2, 3))
    keys = list(df.unit_key)
    bits = [int.from_bytes(b, "little") for b in buf]
    edges = []
    for i, x in enumerate(keys[:-1]):
        upper = np.minimum(labels[i], labels[i + 1 :]).sum(axis=1)
        jset = np.flatnonzero(19 * upper >= 9 * (totals[i] + totals[i + 1 :])) + i + 1
        if not len(jset):
            continue
        mask = np.unpackbits(
            np.frombuffer(buf[i], dtype=np.uint8), bitorder="little"
        ).reshape(len(LAYERS), side, side)
        top = {}
        for step, (block, oriented) in enumerate(
            zip(orientations(tiles[i]), orientations(mask), strict=True)
        ):
            cap = np.minimum(tiles[jset], block).sum(axis=(1, 2, 3))
            ids = jset[19 * cap >= 9 * (totals[i] + totals[jset])]
            if not len(ids):
                continue
            a = int.from_bytes(packed(oriented), "little")
            for j in ids:
                overlap = (a & bits[j]).bit_count()
                if (
                    19 * overlap >= 9 * (totals[i] + totals[j])
                    and overlap > top.get(j, (0, None))[0]
                ):
                    top[j] = (overlap, step)
        for j, (overlap, step) in sorted(top.items()):
            edges.append(
                dict(
                    side=side,
                    key_a=x,
                    key_b=keys[j],
                    intersection=overlap,
                    union=totals[i] + totals[j] - overlap,
                    transform=step,
                )
            )
    return df, pd.DataFrame(edges, columns=EDGE)


def from_source(path, keys):
    """Require the original, pinned distribution. Do not save or extract shapes."""
    from fea.data.archives import read_geometry_pickle

    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != ARCHIVE_SHA:
            raise ValueError("Unexpected ResPlan archive")
    with zipfile.ZipFile(path) as z:
        (name,) = [s for s in z.namelist() if Path(s).name == "ResPlan.pkl"]
        with z.open(name) as f:
            plans = read_geometry_pickle(f)
    assert len(plans) == 17000
    selected = {}
    for plan in plans:
        key = "D2:" + hashlib.sha256(str(plan["id"]).encode()).hexdigest()[:20]
        if key in keys:
            assert key not in selected
            selected[key] = plan
    del plans
    assert set(selected) == keys
    meta = []
    matches = []
    for side in SIDES:
        m, e = scan(((k, raster(selected[k], side)) for k in sorted(keys)), side)
        meta.append(m)
        matches.append(e)
    return pd.concat(meta, ignore_index=True), pd.concat(matches, ignore_index=True)


def components(metadata, edges):
    """Group transitively, using the first opaque record key for each component."""
    counts = metadata.set_index("unit_key").memberships.to_dict()
    adjacent = {k: set() for k in counts}
    if len(counts) != len(metadata) or not metadata.memberships.gt(0).all():
        raise ValueError("Invalid raster manifest")
    for r in edges.itertuples():
        if (
            not r.key_a < r.key_b
            or r.key_a not in counts
            or r.key_b not in counts
            or r.key_b in adjacent[r.key_a]
            or r.transform not in range(8)
            or 10 * r.intersection < 9 * r.union
            or r.intersection <= 0
            or r.intersection > min(counts[r.key_a], counts[r.key_b])
            or r.intersection + r.union != counts[r.key_a] + counts[r.key_b]
        ):
            raise ValueError("Invalid link in the geometric comparison")
        adjacent[r.key_a].add(r.key_b)
        adjacent[r.key_b].add(r.key_a)
    mapping = {}
    for root in sorted(counts):
        if root in mapping:
            continue
        stack = [root]
        while stack:
            k = stack.pop()
            if k not in mapping:
                mapping[k] = root
                stack.extend(adjacent[k])
    return mapping


def cluster_contrasts(full, seed_draws, reference, groups):
    """Re-use the production interval engine. Replace only the D2 sampling key."""
    rows = []
    rng = np.random.default_rng(h2.seed)
    # Traverse D3 as in the analysis to preserve the sequence of random draws.
    for (pop, hh), g in full.groupby(["pop", "household"]):
        for label, (s, b) in h2.contrasts.items():
            a = seed_draws[
                (seed_draws.h == hh[:2])
                & (seed_draws.contrast == label)
                & seed_draws.unit_key.isin(g.unit_key)
            ]
            assert len(a) == a.unit_key.nunique() and set(a.cell) == set(g.cell)
            vals = g.assign(value=g[s] - g[b])
            item = reference.loc[(pop, hh[:2], label)]
            assert np.isclose(vals.value.mean(), item["mean"], rtol=0, atol=1e-12)
            d2 = vals.source.eq("D2")
            vals.loc[d2, "unit_key"] = vals.loc[d2, "unit_key"].map(groups)
            assert vals.unit_key.notna().all()
            ci = h2.cluster_interval(vals, a, rng)
            if pop != "observed":
                continue
            decision = (ci["cluster_seed_lo"] > 0 or ci["cluster_seed_hi"] < 0) and (
                abs(item["mean"]) > max(abs(item.shift_lo), abs(item.shift_hi))
            )
            rows.append(
                dict(
                    h=hh[:2],
                    contrast=label,
                    n=len(vals),
                    mean=item["mean"],
                    shift_lo=item.shift_lo,
                    shift_hi=item.shift_hi,
                    cluster_gate=decision,
                    **ci,
                )
            )
    result = pd.DataFrame(rows)
    p = result.loc[result.contrast == "total", "cluster_seed_p"].sort_values()
    assert len(p) == 4 and len(result) == 12
    result.loc[p.index, "cluster_seed_holm"] = (
        (p * np.arange(4, 0, -1)).cummax().clip(upper=1)
    )
    return result


def check_singleton(results, reference):
    """Confirm control statistics against the archived 12 rows, field by field."""
    control = reference.loc["observed"]
    a = results.set_index(["h", "contrast"])
    assert len(control) == len(a) == 12 and a.index.is_unique
    for k in a:
        np.testing.assert_allclose(
            a[k], control.loc[a.index, k], rtol=0, atol=1e-9, equal_nan=True, err_msg=k
        )


def multiplicity(cases, groups, reps):
    """Each draw selects k components from k, retaining all component members."""
    sample = cases.unit_key.map(groups)
    if sample.isna().any():
        raise ValueError("Bedroom record without a sampling group")
    _, idx = np.unique(sample.to_numpy(), return_inverse=True)
    k = int(idx.max()) + 1
    rng = np.random.default_rng(h2.seed)
    ids = rng.integers(k, size=(reps, k))
    counts = np.bincount(
        (ids + k * np.arange(reps)[:, None]).ravel(), minlength=k * reps
    )
    return counts.reshape(reps, k)[:, idx]


def cluster_bedrooms(cases, groups, reps=2000):
    """Allow the number of records on either side of the criterion to vary."""
    assert cases.n_rooms.gt(0).all() and cases.unit_key.is_unique
    x = cases.reset_index(drop=True)
    weights = multiplicity(x, groups, reps)
    x["two"] = x.places >= 2
    rows = []
    for adjusted in (False, True):
        cells = x.groupby("band") if adjusted else [("all", x)]
        cells = [g for _, g in cells if g.two.nunique() == 2]
        n = sum(len(g) for g in cells)
        assert n
        ok = np.ones(reps, dtype=bool)
        diff = np.zeros((reps, len(bed.OUTCOMES)))
        point = np.zeros(len(bed.OUTCOMES))
        for g in cells:
            for two, arm in g.groupby("two"):
                scale = (1 if two else -1) * len(g) / n
                values = arm[bed.OUTCOMES].to_numpy(float)
                assert np.isfinite(values).all()
                w = weights[:, arm.index]
                denom = w.sum(axis=1)
                ok &= denom > 0
                diff += scale * (w @ values) / np.maximum(denom, 1)[:, None]
                point += scale * values.mean(axis=0)
        valid = int(ok.sum())
        bounds = (
            np.quantile(diff[ok], [0.025, 0.975], axis=0)
            if 5 * valid >= 4 * reps
            else np.full((2, len(point)), np.nan)
        )
        for j, k in enumerate(bed.OUTCOMES):
            rows.append(
                dict(
                    adjusted=adjusted,
                    outcome=k,
                    compared=n,
                    difference=point[j],
                    valid=valid,
                    draws=reps,
                    lo=bounds[0, j],
                    hi=bounds[1, j],
                )
            )
    return pd.DataFrame(rows)


def summarize(meta, edges, keys):
    """Control first. All other calculations use the same outcome records."""
    assert set(meta.side) == set(SIDES) and set(edges.side) <= set(SIDES)
    assert (
        len(meta) == len(keys) * len(SIDES)
        and meta.raster_sha256.str.fullmatch("[0-9a-f]{64}").all()
    )
    full = h2.score_frame()
    seeds = read(R / "h2_seed.csv")
    reference = read(R / "h2.csv").set_index(["pop", "h", "contrast"])
    bedroom = read(R / "bedroom_cohort.csv")
    assert (
        keys == set(bedroom.unit_key) == set(full.loc[full.source == "D2", "unit_key"])
    )
    old = (
        read(R / "bedroom_convergence.csv")
        .query("rule=='window'")
        .set_index(["adjusted", "outcome"])
    )
    marked = set(read(R / "d2_augmented_keys.csv").unit_key)
    counts = []
    outcomes = []
    criterion = []
    for side in (0, *SIDES):
        subset = meta.loc[meta.side == side]
        links = edges.loc[edges.side == side]
        if side:
            assert set(subset.unit_key) == keys
            groups = components(subset, links)
        else:
            groups = {k: k for k in sorted(keys)}
        sizes = pd.Series(groups).value_counts()
        nonsingle = {k for k in keys if sizes[groups[k]] > 1}
        counts.append(
            dict(
                side=side,
                n=len(keys),
                pairs=len(keys) * (len(keys) - 1) // 2 if side else 0,
                links=len(links),
                groups=len(sizes),
                multiple=(sizes > 1).sum(),
                linked=len(nonsingle),
                marked_linked=len(nonsingle & marked),
                largest=sizes.max(),
            )
        )
        contrasts = cluster_contrasts(full, seeds, reference, groups)
        if not side:
            check_singleton(contrasts, reference)
        outcomes.append(contrasts.assign(side=side))
        rooms = cluster_bedrooms(bedroom, groups)
        check = rooms.set_index(["adjusted", "outcome"])
        assert len(old) == len(check) == 8
        for k in ["compared", "difference"]:
            np.testing.assert_allclose(
                check[k], old.loc[check.index, k], rtol=0, atol=1e-10
            )
        criterion.append(rooms.assign(side=side))
    return {
        "group_counts": pd.DataFrame(counts),
        "group_contrasts": pd.concat(outcomes),
        "group_criterion": pd.concat(criterion),
    }


def main(path=None, verify=False):
    keys = set(read(R / "bedroom_cohort.csv").unit_key)
    assert len(keys) == 873 and all(k.startswith("D2:") for k in keys)
    digest = read(R / "h2.csv").config_hash.unique().item()
    manifest = R / "group_rasters.csv"
    links = R / "group_links.csv"
    if path:
        meta, edges = from_source(path, keys)
    else:
        meta = read(manifest).drop(columns="config_hash")
        edges = read(links).drop(columns="config_hash")
    out = summarize(meta, edges, keys)
    if path:
        out.update(group_rasters=meta, group_links=edges)
    for stem, data in out.items():
        p = R / (stem + ".csv")
        data = data.reset_index(drop=True).assign(config_hash=digest)
        if verify:
            pd.testing.assert_frame_equal(
                data, read(p), check_exact=False, rtol=0, atol=1e-10, check_dtype=False
            )
        else:
            data.to_csv(p, index=False, lineterminator="\n")
    print(out["group_counts"].to_string(index=False))
    print(out["group_contrasts"].groupby("side").cluster_gate.sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", type=Path, help="Pinned ResPlan.zip")
    mode.add_argument(
        "--summaries-only", action="store_true", help="Use released pair counts"
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Check saved outputs without replacing them",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = options(parser, "27_r1_groups")
    if not args.dry_run:
        main(args.archive, args.verify)
