"""Rebuild the single-column quantitative figures and their plotted data.

Run the summary and precision scripts first. No chart reads a manuscript value,
summary screenshot, image model or pre-rendered result.
"""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import hashlib
import json

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter
from matplotlib.text import Text
import numpy as np
import pandas as pd
from PIL import Image

INK = "#152A3D"
MUTED = "#415568"
GRID = "#D7DFE4"
PALE = "#F0F4F6"
BLUE = "#00649C"
GOLD = "#D68A00"
GREEN = "#00765C"
PURPLE = "#74518D"
RED = "#9D3F31"
HH = {
    "H1": "Single commuter",
    "H2": "Single remote worker",
    "H3": "Couple",
    "H4": "Parent and child",
}
SYMBOLS = {
    "S0": (BLUE, "o", "-"),
    "S1": (GOLD, "s", (0, (4, 2))),
    "S2": (GREEN, "^", (0, (1.4, 1.2))),
    "S2_kit": (PURPLE, "D", (0, (5, 1.5, 1, 1.5))),
    "kit": (RED, "P", "-"),
}
LABELS = {
    "S0": "S0  Static",
    "S1": "S1  Form only",
    "S2": "S2  Form + time",
    "S2_kit": "S2  Extra search",
    "kit": "S2  Selected kit",
}
COLS = [0.086, 0.582]
WIDTH = 0.394
ROOT = Path("results")
R = ROOT / "r1"


def style() -> None:
    """Use the submission typeface and a metrically similar fallback for replay."""
    family = (
        "Arial"
        if any(x.name == "Arial" for x in fm.fontManager.ttflist)
        else "Liberation Sans"
    )
    if not any(x.name == family for x in fm.fontManager.ttflist):
        family = "DejaVu Sans"
    plt.rcParams.update(
        {
            "font.family": family,
            "font.size": 8.5,
            "axes.labelsize": 9,
            "axes.titlesize": 9.5,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8.5,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": MUTED,
            "axes.linewidth": 0.65,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.unicode_minus": True,
            "lines.solid_capstyle": "round",
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "svg.hashsalt": "paired-layout-study",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
            "legend.handletextpad": 0.5,
            "legend.frameon": False,
        }
    )


def save(fig, output: Path, number: str, dpi: int = 600, sizes: bool = True) -> dict:
    """Render a flattened LZW TIFF, vector reading copy and review previews."""
    output.mkdir(exist_ok=True, parents=True)
    fig.set_dpi(dpi)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    w, h = fig.canvas.get_width_height()
    labels = [v for v in fig.findobj(Text) if v.get_visible() and v.get_text().strip()]
    clipped = []
    for label in labels:
        x0, y0, x1, y1 = label.get_window_extent(renderer).extents
        if x0 < -0.5 or x1 > w + 0.5 or y0 < -0.5 or y1 > h + 0.5:
            clipped.append(label.get_text())
    if clipped:
        raise ValueError(f"{number} extends beyond the page: {clipped[:8]}")
    lo, hi = min(x.get_fontsize() for x in labels), max(
        x.get_fontsize() for x in labels
    )
    assert 8 <= lo <= hi <= 12, (lo, hi)
    if sizes:
        assert 2.63 <= w / dpi <= 7.5 and h / dpi <= 8.75
    tif = output / (number + ".tif")
    # Use the chart canvas at its native resolution. No supersampling or interpolation.
    canvas = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
    # TIFF horizontal differencing improves lossless LZW compression of the shaded views.
    canvas.save(
        tif,
        dpi=(dpi, dpi),
        compression="tiff_lzw",
        tiffinfo={317: 2} if number == "Fig3" else {},
    )
    assert tif.stat().st_size < 10_000_000
    fig.savefig(
        output / (number + ".pdf"),
        dpi=320 if number == "Fig3" else plt.rcParams["savefig.dpi"],
        metadata={
            "Creator": "Study display scripts",
            "CreationDate": None,
            "ModDate": None,
        },
    )
    fig.set_dpi(150)
    fig.canvas.draw()
    preview = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
    preview.save(output / (number + ".png"))
    preview.convert("L").save(output / (number + "-grey.png"))
    plt.close(fig)
    return dict(
        figure=number,
        width_px=w,
        height_px=h,
        dpi=dpi,
        width_in=w / dpi,
        height_in=h / dpi,
        font=plt.rcParams["font.family"][0],
        min_pt=lo,
        max_pt=hi,
        bytes=tif.stat().st_size,
        sha256=hashlib.sha256(tif.read_bytes()).hexdigest(),
    )


def base(ax, xlim, xticks, ylim, yticks, digits=None) -> None:
    """Set limits explicitly so that the zero and full-service curves stay visible."""
    ax.set(xlim=xlim, xticks=xticks, ylim=ylim, yticks=yticks)
    if digits is not None:
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f"{x:.{digits}f}"))
    ax.tick_params(direction="out", length=2.4, width=0.6, pad=2.5)
    ax.grid(axis="y", color=GRID, lw=0.55)


def handle(kind: str, label=None):
    """Encode series with both symbol and line style."""
    c, m, ls = SYMBOLS[kind]
    return Line2D(
        [],
        [],
        label=label or LABELS[kind],
        color=c,
        marker=m,
        ms=4.6,
        lw=1.18,
        mew=0.85,
        mfc="white" if kind in ("S0", "S2_kit") else c,
        ls=ls,
    )


def key(fig, handles, y, ncol=None, spacing=1.5, x=0.5):
    """Keep keys outside data panels."""
    return fig.legend(
        handles=handles,
        ncol=ncol or len(handles),
        loc="center",
        bbox_to_anchor=(x, y),
        borderaxespad=0,
        handlelength=2.25,
        borderpad=0.0,
        columnspacing=spacing,
        labelspacing=0.45,
    )


def label(fig, x, y, s, size=9.5, bold=True, align="left", color=INK):
    return fig.text(
        x,
        y,
        s,
        fontsize=size,
        weight="bold" if bold else "normal",
        color=color,
        ha=align,
        va="center",
    )


def line(fig, x0, x1, y, thickness=0.65, color=GRID):
    fig.add_artist(
        Line2D([x0, x1], [y, y], lw=thickness, color=color, transform=fig.transFigure)
    )


def bin_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reconstruct medians, quartiles and area bound endpoints in 2 m² bins."""
    folder = ROOT / "expA_f1"
    x = pd.read_csv(
        folder / "solutions.csv", low_memory=False, float_precision="round_trip"
    )
    assert len(x) == 31428 and x.validator_pass.all()
    x["pop"] = np.where(x.source == "D3", "D3", "real_plans")
    x["h"] = x.household.str[:2]
    x["mid"] = (x.nia_m2.round(6) // 2) * 2 + 1
    cols = ["pop", "h", "mid"]
    fci = (
        x.groupby(cols + ["strategy"])
        .fci_validator.agg(
            n="size",
            median="median",
            q25=lambda z: z.quantile(0.25),
            q75=lambda z: z.quantile(0.75),
        )
        .reset_index()
    )
    fci["iqr"] = fci.q75 - fci.q25
    ref = fci[fci.strategy == "S0"][cols + ["median"]].copy()
    ref["reference"] = ref.groupby(["pop", "h"])["median"].cummax()
    fci = fci.merge(ref.drop(columns="median"), on=cols, validate="m:1")
    assert fci.n.sum() == 31428
    published = pd.read_csv(folder / "analysis_p1/f0_curves.csv")
    published = published[
        (published.method == "median_bin_cummax")
        & published.reference_pooling.isin(["real_plans", "D3"])
    ].copy()
    published["h"] = published.household.str[:2]
    ver = published.merge(
        ref,
        left_on=["reference_pooling", "h", "area_m2"],
        right_on=cols,
        validate="1:1",
    )
    assert len(ver) == len(ref) == len(published)
    np.testing.assert_allclose(ver.fitted_fci_S0, ver.reference, rtol=0, atol=1e-7)

    ea = pd.read_csv(
        folder / "analysis_p1/paired_equivalent_area.csv",
        low_memory=False,
        float_precision="round_trip",
    )
    ea = ea[
        (ea.method == "median_bin_cummax")
        & (ea.pooling == ea.reference_pooling)
        & ea.pooling.isin(["real_plans", "D3"])
    ].copy()
    ea["pop"] = ea.pooling
    ea["mid"] = (ea.nia_m2.round(6) // 2) * 2 + 1
    ea["h"] = ea.household.str[:2]
    ea["lo"] = ea.delta_ea_lower_bound_m2.fillna(ea.delta_ea_m2)
    ea["hi"] = ea.delta_ea_upper_bound_m2.fillna(ea.delta_ea_m2).where(
        ~ea.delta_ea_upper_bound_unbounded, np.inf
    )
    assert (ea.lo <= ea.hi + 1e-8).all()
    ea["pct_lo"] = ea.lo * 100 / ea.nia_m2
    ea["pct_hi"] = ea.hi * 100 / ea.nia_m2
    g = ea.groupby(cols)
    bounds = g[["lo", "hi", "pct_lo", "pct_hi"]].median()
    bounds["n"] = g.size()
    assert bounds.n.sum() == 10476
    bounds = bounds.reset_index()
    archive = pd.read_csv(ROOT / "g3/area_summary.csv")
    archive = archive[
        (archive.stratum == "area_bin")
        & (archive.pooling == archive.reference_pooling)
        & archive.pooling.isin(["real_plans", "D3"])
    ].copy()
    archive["mid"] = archive.area_bin_lo + 1
    archive["pop"] = archive.pooling
    archive["h"] = archive.household.str[:2]
    v = archive.merge(bounds, on=cols, validate="1:1")
    assert len(v) == len(bounds) == len(archive) and (v.n == v.n_units).all()
    for k, kind, suffix in [
        ("lo", "lower", "m2"),
        ("hi", "upper", "m2"),
        ("pct_lo", "lower", "pct_nia"),
        ("pct_hi", "upper", "pct_nia"),
    ]:
        expected = v["all_pair_median_delta_ea_" + kind + "_" + suffix].fillna(np.inf)
        np.testing.assert_allclose(v[k], expected, rtol=0, atol=1e-7)
    return fci, bounds


def header(fig, index: int, top: float, title: str) -> None:
    """Align each household label with both panels in its row."""
    label(fig, 0.016, top, chr(65 + index), 10, True, color=BLUE)
    label(fig, 0.066, top, title, 9.5)
    line(fig, 0.46, 0.986, top, 0.6)


def panels(fig, titles: tuple[str, str]) -> None:
    """Column headers for the two populations or two measurement scales."""
    for x, s in zip(COLS, titles):
        label(fig, x + WIDTH / 2, 0.868, s, 9.2, True, "center")
    label(fig, 0.5, 0.022, "Net internal area (m²)", 9, False, "center")


def plot_series(ax, x, y, k, lw=1.1, ms=4.2):
    """Use concentric marker sizes to indicate coinciding strategies."""
    color, marker, ls = SYMBOLS[k]
    face = {"S0": "white", "S2_kit": "none"}.get(k, color)
    ax.plot(
        x,
        y,
        c=color,
        marker=marker,
        ms=ms,
        markeredgewidth=0.9,
        mfc=face,
        lw=lw,
        ls=ls,
        zorder={"S0": 3, "S1": 4, "S2": 5, "S2_kit": 6, "kit": 7}[k],
    )


def capacity(frame: pd.DataFrame, dispersion: bool = False):
    """Figs 4 and 6, four households by two sources."""
    fig = plt.figure(figsize=(5.2, 7.15))
    key(fig, [handle(k) for k in ["S0", "S1", "S2"]], 0.972, spacing=2.4)
    if dispersion:
        label(
            fig,
            0.50,
            0.924,
            "Interquartile range of functional capacity (FCI)",
            9,
            False,
            "center",
        )
    else:
        label(fig, 0.104, 0.928, "Median FCI", 9, True)
        key(
            fig,
            [
                Line2D(
                    [], [], c=INK, ls=(0, (4, 3)), lw=1.05, label="Static reference"
                ),
                Line2D([], [], c=MUTED, ls=":", lw=1, label="FCI = 0.95"),
            ],
            0.928,
            spacing=2.2,
            x=0.61,
        )
    line(fig, 0.014, 0.985, 0.9)
    panels(fig, ("Observed plans  (n = 2,109)", "Generated shells  (n = 510)"))
    for i, (h, name) in enumerate(HH.items()):
        top = 0.828 - i * 0.2
        header(fig, i, top, name)
        for j, pop in enumerate(["real_plans", "D3"]):
            obs = j == 0
            ax = fig.add_axes([COLS[j], top - 0.155, WIDTH, 0.125])
            xlim, xticks = (
                ((15.5, 50.0), [16, 24, 32, 40, 48])
                if obs
                else ((7.5, 42.0), [8, 16, 24, 32, 40])
            )
            g = frame[(frame["pop"] == pop) & (frame.h == h)].sort_values("mid")
            if dispersion:
                ylim, ticks = (
                    ((-0.016, 0.25), [0, 0.08, 0.16, 0.24])
                    if obs
                    else ((-0.04, 0.62), [0, 0.2, 0.4, 0.6])
                )
                base(ax, xlim, xticks, ylim, ticks, 2 if obs else 1)
            else:
                ylim, ticks = (
                    ((0.58, 1.035), [0.6, 0.7, 0.8, 0.9, 1])
                    if obs
                    else ((0, 1.07), [0, 0.25, 0.5, 0.75, 1])
                )
                base(ax, xlim, xticks, ylim, ticks, 1 if obs else 2)
                ax.axhline(0.95, color=MUTED, ls=(0, (1.2, 1.5)), lw=0.85, zorder=1)
            for k, sz in zip(("S0", "S1", "S2"), (5.0, 3.5, 3.0)):
                z = g[g.strategy == k]
                plot_series(
                    ax, z.mid, z["iqr" if dispersion else "median"], k, lw=1.0, ms=sz
                )
            if not dispersion:
                q = g[g.strategy == "S0"]
                ax.plot(q.mid, q.reference, color=INK, lw=0.9, ls=(0, (4, 3)), zorder=6)
    return fig


def gain(frame: pd.DataFrame):
    """Fig 5. Bound pairs within each group before taking medians."""
    fig = plt.figure(figsize=(5.2, 7.15))
    key(
        fig,
        [
            Line2D(
                [],
                [],
                color=BLUE,
                marker="o",
                mfc="white",
                ms=4.5,
                lw=1.1,
                label="Observed plans",
            ),
            Line2D(
                [], [], color=RED, marker="s", ms=3.4, lw=1.1, label="Generated shells"
            ),
        ],
        0.973,
        spacing=2.6,
    )
    key(
        fig,
        [
            Line2D([], [], color=INK, ls=":", lw=1.15, label="Finite upper bound"),
            Line2D(
                [], [], color=INK, marker="^", ms=4.5, ls="", label="Unbounded above"
            ),
            Line2D([], [], color="#787E82", marker="o", ms=4.5, ls="", label="n < 10"),
        ],
        0.929,
        spacing=1.2,
    )
    line(fig, 0.014, 0.985, 0.9)
    panels(fig, ("Median gain (m²)", "Median gain (% of NIA)"))
    levels = [
        [[0, 1, 2], [0, 5, 10, 15, 20]],
        [[0, 1, 2], [0, 5, 10, 15, 20]],
        [[0, 6, 12, 18], [0, 25, 50, 75, 100]],
        [[0, 2, 4, 6, 8], [0, 10, 20, 30, 40]],
    ]
    for i, (h, name) in enumerate(HH.items()):
        top = 0.828 - i * 0.2
        header(fig, i, top, name)
        for j, prefix in enumerate(["", "pct_"]):
            ax = fig.add_axes([COLS[j], top - 0.155, WIDTH, 0.125])
            ticks = levels[i][j]
            y = ticks[-1]
            base(ax, (7, 51), [10, 20, 30, 40, 50], (-0.07 * y, 1.09 * y), ticks)
            for pop, color, marker, size in (
                ("real_plans", BLUE, "o", 4.7),
                ("D3", RED, "s", 3.15),
            ):
                g = frame[(frame["pop"] == pop) & (frame.h == h)].sort_values("mid")
                x, lo, hi = (
                    g.mid.to_numpy(),
                    g[prefix + "lo"].to_numpy(),
                    g[prefix + "hi"].to_numpy(),
                )
                finite = np.isfinite(hi)
                sparse = (g.n < 10).to_numpy()
                upper = np.where(finite, hi, np.nan)
                ax.fill_between(x, lo, upper, fc=color, alpha=0.16, zorder=2)
                ax.plot(x, upper, color=color, ls=(0, (1.4, 1.5)), lw=1.0, zorder=3)
                ax.plot(x, lo, color=color, ls="-", lw=1.1, zorder=4)
                for select in (sparse, ~sparse):
                    c = "#757B80" if np.any(select & sparse) else color
                    if not select.any():
                        continue
                    for bounded in (True, False):
                        use = select & (finite == bounded)
                        if not use.any():
                            continue
                        ax.plot(
                            x[use],
                            lo[use],
                            marker=marker if bounded else "^",
                            ms=size if bounded else 5.3,
                            mew=0.9,
                            mec=c,
                            mfc=("white" if pop == "real_plans" and bounded else c),
                            ls="",
                            zorder=5,
                        )
    return fig


def hong_kong(out: Path):
    """Fig 7. Report template-grid proportions, supported crossings and counts."""
    data = pd.read_csv(R / "display/hk_area_m2.csv")
    crossings = pd.read_csv(R / "crossings_precision.csv")
    f = crossings[
        (crossings["pop"] == "HK")
        & (crossings.h == "H3")
        & (crossings.tau == 0.95)
        & (crossings.right == "single")
    ].set_index("left")
    g = pd.read_csv(R / "display/hk_band.csv")
    assert len(data) == 169 and (data.n == 30).all() and len(f) == 5
    assert not f.loc["S0", "supported"]
    data.to_csv(out / "Fig7_grid.csv", index=False)
    f.to_csv(out / "Fig7_crossings.csv")
    g.to_csv(out / "Fig7_bands.csv", index=False)
    fig = plt.figure(figsize=(5.2, 7.55))
    key(fig, [handle(k) for k in ("S0", "S1", "S2")], 0.976, spacing=2.25)
    label(fig, 0.03, 0.94, "A–C  Adequate units (%)", 8.45)
    key(fig, [handle(k) for k in ("S2_kit", "kit")], 0.940, spacing=1.5, x=0.637)
    line(fig, 0.013, 0.985, 0.913)
    # Every strategy has 30 dwellings per nominal area. Marker shapes and
    # dash patterns are retained in the single-column grayscale proof.
    info = [
        ("H1", "Single commuter", ["S0", "S1", "S2", "S2_kit", "S2_compact_kit"]),
        ("H3", "Couple", ["S0", "S1", "S2", "S2_kit", "S2_larger_kit"]),
        ("H4", "Parent and child", ["S0", "S1", "S2"]),
        ("H3", "Couple, mean quality score", ["S2_kit", "S2_larger_kit"]),
    ]
    w = 0.398
    for i, (hh, name, arms) in enumerate(info):
        left = [0.084, 0.58][i % 2]
        top = 0.884 - 0.229 * (i // 2)
        label(fig, left - 0.07, top, chr(65 + i), 10, True, color=BLUE)
        label(fig, left - 0.018, top, name, 9.35)
        ax = fig.add_axes([left, top - 0.169, w, 0.135])
        q = i == 3
        base(
            ax,
            (7.6, 20.4),
            [8, 11, 14, 17, 20],
            (-0.055, 1.06),
            [0, 0.25, 0.5, 0.75, 1],
            2 if q else None,
        )
        if not q:
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0%}"))
        if i in (1, 3):
            a, b = (12.5, 16.5) if i == 1 else (7.6, 12.5)
            ax.axvspan(a, b, fc="#E1E8ED", zorder=0)
        for st in arms:
            k = st if st in SYMBOLS else "kit"
            z = data[(data.h == hh) & (data.strategy == st)].sort_values("area_m2")
            assert len(z) == 13
            plot_series(
                ax,
                z.area_m2,
                z["fciq_mean" if q else "share"],
                k,
                1.05,
                {"S0": 4.6, "S1": 4.0, "S2": 3.6, "S2_kit": 4.7, "kit": 4.2}[k],
            )
    label(fig, 0.5, 0.429, "Net internal area (m²)", 9, False, "center")
    line(fig, 0.013, 0.985, 0.405)
    label(fig, 0.014, 0.377, "E", 10, True, color=BLUE)
    label(fig, 0.066, 0.377, "Couple, area at 50% adequacy (m²)", 9.5)
    ax = fig.add_axes([0.331, 0.207, 0.353, 0.147])
    ax.set_xlim(14, 20.1)
    ax.set_xticks([14, 16, 18, 20])
    ax.set_ylim(4.5, -0.5)
    ax.set_yticks([])
    ax.tick_params(axis="x", length=2.1, pad=2.4)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.spines["left"].set_visible(False)
    for i, (k, arm, txt) in enumerate(
        [
            ("S0", "S0", "S0  Static"),
            ("S1", "S1", "S1  Form only"),
            ("S2", "S2", "S2  Form + time"),
            ("S2_kit", "S2_catalogue_optimized", "S2  Extra search"),
            ("kit", "S2_larger_kit", "S2  Larger kit"),
        ]
    ):
        c, m, _ = SYMBOLS[k]
        v = f.loc[arm]
        ax.text(
            -0.84,
            i,
            txt,
            ha="left",
            va="center",
            transform=ax.get_yaxis_transform(),
            fontsize=8.5,
        )
        if v.supported:
            ax.errorbar(
                v.point,
                i,
                xerr=[[v.point - v.lo], [v.hi - v.point]],
                color=c,
                capsize=2.2,
                lw=1.25,
                marker=m,
                ms=4.3,
                mfc=c,
                mec=c,
                mew=0.85,
            )
            val = f"{v.point:.2f}  [{v.lo:.2f}, {v.hi:.2f}]"
        else:
            val = "No crossing in 8–20 m²"
        ax.text(
            1.05,
            i,
            val,
            ha="left",
            va="center",
            transform=ax.get_yaxis_transform(),
            fontsize=8.45,
        )
    line(fig, 0.013, 0.985, 0.156)
    label(fig, 0.014, 0.129, "F", 10, True, color=BLUE)
    label(fig, 0.066, 0.129, "Couple, matched catalogue and larger kit", 9.5)
    # Separate columns avoid overlaying counts and mean scores on one scale.
    label(fig, 0.481, 0.094, "Adequate at 13–16 m²", 8.55, True, "center")
    label(fig, 0.815, 0.094, "Mean score at 8–12 m²", 8.55, True, "center")
    for i, (s, name, k) in enumerate(
        [("S2_kit", "Extra search", "S2_kit"), ("S2_larger_kit", "Larger kit", "kit")]
    ):
        row = 0.058 - 0.034 * i
        hue, marker, _ = SYMBOLS[k]
        fig.add_artist(
            Line2D(
                [0.084],
                [row],
                transform=fig.transFigure,
                linestyle="",
                marker=marker,
                ms=4.9,
                c=hue,
                mfc=hue if k == "kit" else "white",
            )
        )
        label(fig, 0.111, row, name, 8.7, False)
        z = g[(g.h == "H3") & (g.strategy == s)].set_index("band")
        v = z.loc["13-16"]
        label(fig, 0.481, row, f"{int(v.adequate)} / {int(v.n)}", 8.8, False, "center")
        label(fig, 0.815, row, f"{z.loc['8-12','fciq_mean']:.3f}", 8.8, False, "center")
    return fig


def main(out: Path) -> None:
    """Write high-resolution figures and the scalar panels used for checks."""
    style()
    out.mkdir(parents=True, exist_ok=True)
    fci, ea = bin_data()
    fci.to_csv(out / "Fig4_6_bins.csv", index=False)
    ea.to_csv(out / "Fig5_bounds.csv", index=False)
    records = []
    for number, draw in [
        (4, lambda: capacity(fci)),
        (5, lambda: gain(ea)),
        (6, lambda: capacity(fci, True)),
        (7, lambda: hong_kong(out)),
    ]:
        info = save(draw(), out, "Fig" + str(number))
        records.append(info)
        print(
            info["figure"],
            info["width_px"],
            info["height_px"],
            info["bytes"],
            info["font"],
        )
    (out / "quantitative.json").write_text(
        json.dumps(records, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        main(args.out)
