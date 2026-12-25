"""Typeset the supporting figure panels from case records and original views.

These figures can be inserted as vector artwork above their separate legends.
S2 uses archived Blender projections without changing furniture or cameras.
"""

from __future__ import annotations

from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd

D = import_module("19_r1_diagrams")
S = import_module("19_r1_supplement")
d, g, Sheet = D.d, D.g, D.Sheet
BLUE, RED, GREEN, INK, GRID, MUTED = d.BLUE, d.RED, d.GREEN, d.INK, d.GRID, d.MUTED
COLORS = [BLUE, "#B07400", GREEN, d.PURPLE]
R = Path("results")
FILES = R / "r1" / "display"


def save(fig, folder, code):
    fig.set_dpi(160)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    w, h = fig.canvas.get_width_height()
    objects = [
        obj for obj in fig.findobj(Text) if obj.get_text().strip() and obj.get_visible()
    ]
    for t in objects:
        x, y, z, v = t.get_window_extent(renderer).extents
        if min(x, y, w - z, h - v) < -1.1:
            raise ValueError(f"{code} clipped {t.get_text()} {(x,y,z,v)}")
    assert min(t.get_fontsize() for t in objects) >= 8
    fig.savefig(
        folder / (code + ".pdf"),
        dpi=320,
        metadata={
            "Creator": "Study display scripts",
            "CreationDate": None,
            "ModDate": None,
        },
    )
    fig.savefig(folder / (code + ".png"), dpi=124)
    plt.close(fig)
    print(code, (folder / (code + ".pdf")).stat().st_size, flush=True)


def homes(out):
    sample = pd.read_csv(g.A / "sample.csv")
    examples = g.document(R / "corpus/sample_units.json")["units"]
    fig = plt.figure(figsize=(7, 5.9))
    ax = fig.add_axes([0.098, 0.58, 0.875, 0.362])
    d.label(fig, 0.015, 0.969, "A", 10, True, color=BLUE)
    d.label(fig, 0.055, 0.969, "Dwellings by net internal area", 10)
    cuts = np.arange(8, 52, 2)
    names = {"D1": "Swiss Dwellings", "D2": "ResPlan", "D3": "Generated shells"}
    dat = []
    count = 0
    for (k, b), c, style in zip(
        sample.groupby("source"), COLORS, ["-", (0, (5, 2)), (0, (2, 1.2))]
    ):
        h, edges = np.histogram(b.nia_m2.round(6), bins=cuts)
        assert h.sum() == len(b)
        count += h.sum()
        dat.extend(
            dict(source=k, lower=lo, upper=hi, n=n)
            for lo, hi, n in zip(edges[:-1], edges[1:], h)
        )
        ax.stairs(
            h,
            edges,
            lw=1.75,
            color=c,
            ls=style,
            label=f"{k}   {names[k]}  (n = {len(b):,})",
        )
    assert count == 2619
    pd.DataFrame(dat).to_csv(out / "S1_bins.csv", index=False)
    ax.set(
        xticks=[8, 14, 20, 26, 32, 38, 44, 50],
        xlim=(7.7, 50.5),
        ylim=(0, None),
        xlabel="Net internal area (m²)",
        ylabel="Dwellings per 2 m² bin",
    )
    ax.grid(axis="y", color=GRID, lw=0.65)
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(0.015, 0.995),
        labelspacing=0.7,
        frameon=True,
        framealpha=1,
        facecolor="white",
        edgecolor="none",
    )
    d.label(fig, 0.015, 0.464, "B", 10, True, color=BLUE)
    d.label(fig, 0.055, 0.464, "Examples of normalized plans", 10)
    valid = set(sample.unit_key)
    seen = []
    for i, source in enumerate(names):
        unit = g.Unit.from_dict(
            next(
                a for a in examples if a["source"] == source and a["unit_key"] in valid
            )
        )
        seen.append(
            dict(source=source, unit_key=unit.unit_key, nia_m2=unit.interior.area)
        )
        left = 0.045 + 0.326 * i
        ax = fig.add_axes([left, 0.13, 0.278, 0.259])
        g.draw_unit(ax, unit, short=True)
        ax.set(xlabel="", ylabel="", title="", xticks=[], yticks=[])
        ax.axis("off")
        d.label(
            fig,
            left + 0.139,
            0.416,
            f"{source}    {unit.interior.area:.1f} m²",
            9.25,
            True,
            "center",
        )
    pd.DataFrame(seen).to_csv(out / "S1_examples.csv", index=False)
    labels = [
        Patch(facecolor=c, edgecolor=GRID, label=key.replace("_", " ").capitalize())
        for key, c in g.PLAN_COLORS.items()
    ]
    d.key(fig, labels, 0.088, spacing=1.2)
    d.key(
        fig,
        [
            Line2D([], [], color=c, label=n, lw=2)
            for c, n in [
                ("#bf2441", "Entrance"),
                ("#dc8c18", "Other door"),
                ("#167dcc", "Window"),
                ("#333333", "Wall"),
            ]
        ],
        0.031,
        spacing=1.6,
    )
    return fig


def views(area):
    cut = area == 10
    p = Sheet(7, 4.87 if cut else 7.22)
    rr = g.A / "analysis/layout_selection.csv"
    src = pd.read_csv(rr)
    src = src[(src.purpose == "showcase") & (src.target_nia_m2 == area)]
    sol = pd.read_csv(g.A / "solutions.csv", low_memory=False)
    v = sol.merge(
        src,
        on=["unit_key", "household", "strategy"],
        validate="1:1",
        suffixes=("", "_ref"),
    )
    assert len(v) == 3 and np.isclose(v.tb, 0).all()
    v = v.set_index("strategy")
    label = (
        "Generated shell with the toilet enclosure cut away"
        if cut
        else "Swiss Dwellings plan"
    )
    p.heading(10, "A" if cut else "B", f"{label}, {v.nia_m2.iloc[0]:.2f} m²")
    for k, t in enumerate(["Night", "Workday", "Dinner"]):
        p.txt(86 + 166 * k, 35, t, 9.6, True, ha="center")

    def show(path, x, y, w, h):
        im = D.r1_panels.read(path)
        ax = p.ax(x, y, w, h)
        ax.imshow(im, interpolation="lanczos")
        ax.axis("off")

    for j, (s, name) in enumerate([("S0", "Static"), ("S2", "Form + time")]):
        y = 55 + j * 151
        p.txt(6, y, f"{s}   {name}", 9.7, True)
        p.txt(
            497,
            y,
            f"FCI {v.loc[s,'fci_validator']:.3f}     TB {v.loc[s,'tb']:.2f}",
            9.25,
            True,
            ha="right",
        )
        for k, slot in enumerate(D.SLOTS):
            fn = f"showcase_{area}_{s}_{slot}"
            path = (
                g.RENDERS / "polish" / (fn + "_cutaway.png")
                if cut
                else g.RENDERS / "stills" / (fn + ".png")
            )
            show(path, 6 + k * 166, y + 11, 160, 120)
        if not cut:
            p.txt(126 + 252 * j, 351, f"{s}   Workday detail", 9.35, True, ha="center")
            show(
                g.RENDERS / "polish" / f"showcase_30_{s}_day_detail.png",
                6 + j * 251,
                364,
                241,
                151,
            )
    return p.fig


def benchmark():
    a = pd.read_csv(FILES / "benchmark_summary.csv")
    pairs = pd.read_csv(FILES / "benchmark_pairs.csv")
    assert len(a) == 4 and len(pairs) == 200
    prod = a[a.method == "production"].iloc[0]
    p = Sheet(7, 5.38)
    titles = ["Valid layouts (%)", "Mean S2 capacity", "Mean elapsed time (s)"]
    noms = [
        "CP-SAT alone",
        "Greedy placement",
        "Simulated annealing",
        "Production (S0–S2)",
    ]
    colors = [MUTED, MUTED, MUTED, BLUE]
    for j, (title, v, bound, fmt) in enumerate(
        zip(
            titles,
            [100 * a.n_valid / a.n, a["mean"], a.runtime_mean],
            [100, 1, 120],
            [".0f", ".4f", ".2f"],
        )
    ):
        x = 109 + 131 * j
        p.txt(x, 11, chr(65 + j), 10.3, True, BLUE)
        p.txt(x + 13, 11, title, 9.25, True)
        ax = p.ax(x, 31, 86, 111)
        ax.set(
            xlim=(0, bound), ylim=(3.5, -0.5), yticks=[], xticks=[0, bound / 2, bound]
        )
        ax.tick_params(length=2, pad=2)
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.barh(range(4), v, color=colors, height=0.50)
        for i, (n, f) in enumerate(zip(noms, v)):
            if not j:
                p.txt(6, 31 + (i + 0.5) * 111 / 4, n, 8.8, i == 3)
            p.txt(
                x + 124,
                31 + (i + 0.5) * 111 / 4,
                format(f, fmt),
                8.45,
                i == 3,
                ha="right",
            )
    p.line([(6, 170), (497, 170)])
    p.heading(190, "D", "Difference from the highest S2 score found for each pair", 326)
    y = (
        pairs.loc[~pairs.matches_highest, "deficit"]
        .sort_values(ascending=False)
        .to_numpy()
    )
    assert len(y) == prod.n_below_best
    ax = p.ax(48, 218, 220, 124)
    ax.set(
        xlim=(0.5, len(y) + 0.5),
        ylim=(0, 0.251),
        xticks=np.arange(1, len(y) + 1),
        yticks=[0, 0.05, 0.10, 0.15, 0.20, 0.25],
        ylabel="FCI shortfall",
        xlabel="Pairs below the highest score, ranked by shortfall",
    )
    ax.bar(np.arange(1, len(y) + 1), y, width=0.67, color=RED)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.tick_params(length=2.1, pad=3)
    p.rect(294, 211, 203, 146, D.LIGHT)
    for j, (txt, v) in enumerate(
        [
            ("At the highest score", f"{prod.n_tied_or_best:.0f} / {prod.n:.0f}"),
            ("Below the highest score", f"{len(y)} / {prod.n:.0f}"),
            ("Mean over all 200 pairs", f"{prod.mean_deficit_all:.4f}"),
            ("Mean over the 11 below best", f"{prod.mean_deficit_if_below:.4f}"),
        ]
    ):
        p.txt(305, 231 + j * 34, txt, 9.0)
        p.txt(487, 231 + j * 34, v, 9.25, True, ha="right")
        if j < 3:
            p.line([(305, 248 + j * 34), (487, 248 + j * 34)])
    return p.fig


def signed(v, fmt):
    if not np.isfinite(v):
        return "—"
    if round(v, int(fmt[1:-1])) == 0:
        return format(0, fmt)
    return format(v, "+" + fmt).replace("-", "−")


def sensitivity(second):
    """Two paired matrices per page. Numbers and direction survive gray printing."""
    z = pd.read_csv(FILES / "sensitivity_arms.csv")
    p = Sheet(7, 8.04)
    opts = [
        ("A", "Change in mean S2 capacity", "change_mean_fci_S2", 1, ".4f"),
        (
            "B",
            "Change in S2 adequacy (percentage points)",
            "change_adequate_S2",
            100,
            ".1f",
        ),
        (
            "C",
            "Change in the conditional median area gain (m²)",
            "change_median_saving_m2",
            1,
            ".2f",
        ),
        (
            "D",
            "Change in the S0 minus S2 crossing difference (m²)",
            "change_delta_point",
            1,
            ".2f",
        ),
    ]
    left, width = 145, 88.25
    for idx, (letter, title, metric, mult, fmt) in enumerate(
        opts[2:4] if second else opts[:2]
    ):
        y = idx * 282
        p.heading(y + 11, letter, title, 315)
        p.txt(
            498,
            y + 11,
            "Change from matched control",
            8.25,
            False,
            MUTED,
            "right",
            bbox={"fc": "white", "ec": "none", "pad": 2},
        )
        p.txt(7, y + 35, "Assumption tested", 8.9, True)
        for i, h in enumerate(
            ["Commuter", "Remote worker", "Couple", "Parent and child"]
        ):
            p.txt(left + (i + 0.5) * width, y + 35, h, 8.85, True, ha="center")
        p.line([(6, y + 44), (498, y + 44)], c=MUTED)
        bound = float(z[metric].abs().max()) * mult
        for k, (_, _, label) in enumerate(S.CONDITIONS):
            gk = z[z.condition_id == k].sort_values("household")
            yy = y + 51.6 + 14.6 * k
            if k in (3, 5, 8):
                p.line([(6, yy - 7.3), (498, yy - 7.3)], c=MUTED, lw=0.7)
            if k >= 8:
                label = "Omit " + label[0].lower() + label[1:]
            p.txt(7, yy, label, 8.65)
            for j, (_, row) in enumerate(gk.iterrows()):
                x = left + j * width
                amt = row[metric] * mult
                missing = not np.isfinite(amt)
                warn = (
                    letter == "D"
                    and not missing
                    and row.change_delta_status != "reported"
                )
                if missing:
                    fill = "#F0F1F2"
                elif abs(amt) < 1e-9:
                    fill = "#FFFFFF"
                else:
                    color = (
                        np.array([0.49, 0.745, 0.838])
                        if amt > 0
                        else np.array([0.949, 0.650, 0.463])
                    )
                    fill = 1 - (1 - color) * np.sqrt(abs(amt) / bound)
                p.rect(x + 0.9, yy - 6.65, width - 1.8, 13.3, fill)
                p.txt(
                    x + width / 2,
                    yy,
                    signed(amt, fmt) + ("†" if warn else ""),
                    8.55,
                    False,
                    MUTED if missing else INK,
                    "center",
                )
        p.line([(6, y + 263.4), (498, y + 263.4)], c=MUTED)
    note = (
        "—   No supported point      †   Point available, fewer than 80% of joint bootstrap draws supported"
        if second
        else "Positive changes appear in blue and negative changes in orange. Shading is scaled separately in each panel."
    )
    p.txt(252, 564, note, 8.65, False, MUTED, "center")
    return p.fig


def kits(out):
    """Read all state dimensions from the selected configurations at one scale."""
    kp = g.K / "kit.yaml"
    audit = g.document(g.K / "release_manifest.json")
    assert audit["passed"] and g.sha256_file(kp) == audit["files"][kp.as_posix()]
    items = g.document(kp)["by_household"]
    config = g.load_config(g.CONFIG)
    effects = pd.read_csv(g.K / "paired_effects.csv")
    p = Sheet(7, 6.82)
    rows = []
    p.heading(11, "A", "Furniture footprints at a common scale", 225)
    p.txt(
        252,
        32,
        "Width × depth (m)",
        8.5,
        False,
        MUTED,
        "center",
        bbox={"fc": "white", "ec": "none", "pad": 2},
    )
    p.line([(252, 46), (252, 297)])
    for j, (hh, sel) in enumerate(items.items()):
        pick = sel["kit"]
        kit, quality = g.kit_configuration(config, hh, pick)
        assert quality == pick["qualities"]
        cfg = kit["furniture"]
        x = 8 + 251 * j
        title = ("Single commuter, compact kit", "Couple, larger kit")[j]
        p.txt(x + 117, 52, title, 9.8, True, ha="center")
        for i, s in enumerate(["Deployed", "Stowed"]):
            p.txt(x + 88 + i * 99, 72, s, 8.9, True, ha="center")
        for k, (name, title, fn) in enumerate(
            zip(
                [g.BED[hh][0], "fold_down_desk", "drop_leaf_table", "wardrobe"],
                ["Wall bed", "Fold-down\ndesk", "Drop-leaf\ntable", "Wardrobe"],
                ["sleep", "work", "dine", "storage"],
            )
        ):
            low = [150, 196, 249, 293][k]
            p.txt(x, low - [39, 22, 24, 20][k], title, 8.55, True)
            for i, state in enumerate(["deployed", "stowed"]):
                if k == 3 and i == 1:
                    continue
                body = (
                    cfg["static_items"][name]
                    if k == 3
                    else cfg["transformable_items"][name]["states"][state]
                )
                w, b = body["footprint"]
                rows.append(
                    dict(
                        household=hh,
                        kit=pick["kit_id"],
                        item=name,
                        state=state if k < 3 else "static",
                        width=w,
                        depth=b,
                        storage=body.get("storage_units"),
                    )
                )
                xc = x + 88 + i * 99
                scale = 26.5
                p.rect(
                    xc - w * scale / 2,
                    low - 13 - b * scale,
                    w * scale,
                    b * scale,
                    g.FUNCTIONS[fn],
                    ec=INK,
                    lw=0.75,
                    alpha=0.69,
                    hatch="///" if i else None,
                )
                p.txt(xc, low - 5, f"{w:.2f} × {b:.2f}", 8.45, ha="center")
                if k == 3:
                    p.txt(
                        x + 187,
                        low - 19,
                        f"Fixed footprint\n{body['storage_units']:.1f} storage units",
                        8.4,
                        False,
                        MUTED,
                        "center",
                    )
            p.line([(x, low + 4), (x + 230, low + 4)])
    pd.DataFrame(rows).to_csv(out / "S5_dimensions.csv", index=False)
    p.heading(317, "B", "Training and transfer results", 191)
    for j, (hh, sel) in enumerate(items.items()):
        x = 7 + 251 * j
        p.rect(x, 334, 239, 19, D.LIGHT)
        p.txt(x + 4, 344, "Training, n = 30", 8.75, True)
        p.txt(x + 139, 344, "Mean score", 8.6, True, ha="center")
        p.txt(x + 209, 344, "Adequate", 8.6, True, ha="center")
        for k, (opt, title) in enumerate(
            [
                ("catalogue", "Catalogue"),
                ("selected", "Selected kit"),
                ("bespoke", "Bespoke"),
            ]
        ):
            y = 365 + k * 15
            p.txt(x + 4, y, title)
            p.txt(x + 139, y, f"{sel[opt+'_fciq']:.4f}", ha="center")
            p.txt(
                x + 209, y, f"{sel[opt+'_adequate']} / {sel['n_training']}", ha="center"
            )
        p.rect(x, 407, 239, 19, D.TINT)
        p.txt(x + 4, 417, "Kit / catalogue", 8.75, True)
        p.txt(x + 139, 417, "Mean score", 8.6, True, ha="center")
        p.txt(x + 209, 417, "Adequate", 8.6, True, ha="center")
        for k, (src, title) in enumerate(
            [("heldout", "Held-out shells"), ("real", "Observed ≤20 m²")]
        ):
            rec = effects[(effects.household == hh) & (effects.cohort == src)].iloc[0]
            y = 439 + k * 18
            p.txt(x + 4, y, title)
            p.txt(
                x + 139,
                y,
                f"{rec.mean_kit_fciq:.3f} / {rec.mean_catalogue_fciq:.3f}",
                8.55,
                ha="center",
            )
            p.txt(
                x + 209,
                y,
                f"{rec.kit_adequate} / {rec.catalogue_adequate}",
                ha="center",
            )
            assert rec.n_pairs == 15
    p.txt(
        252,
        481,
        "Transfer samples contain 15 pairs each. Adequacy uses a quality-weighted score of at least 0.95.",
        8.75,
        False,
        MUTED,
        "center",
    )
    return p.fig


def rooms():
    repro = pd.read_csv(g.R / "reproduction.csv").query(
        "condition=='paper_envelope_catalogue_only'"
    )
    wide = repro.pivot(
        index="household", columns="strategy", values="free_activity_area_day_m2"
    )
    summary = pd.read_csv(g.R / "generalization_summary.csv")
    z = summary[summary.scope == "overall"].set_index(["population", "household"])
    bridge = pd.read_csv(g.R / "bridge.csv").query(
        "reference_scope=='population_specific' and reference_pooling=='real_plans'"
    )
    orig = pd.read_csv(g.R / "source_values.csv").set_index("quantity").value
    p = Sheet(7, 4.44)
    titles = [("A", "Room example"), ("B", "Area left free"), ("C", "Observed plans")]
    for j, (letter, t) in enumerate(titles):
        p.txt(5 + j * 169, 12, letter, 10.5, True, BLUE)
        p.txt(22 + j * 169, 12, t, 9.75, True)
    for x in [156, 329]:
        p.line([(x, 32), (x, 282)])
    ax = p.ax(37, 52, 107, 159)
    ax.set(
        xlim=(-0.5, 1.5),
        ylim=(0, 10.5),
        xticks=[0, 1],
        xticklabels=["H1", "H2"],
        yticks=[0, 2, 4, 6, 8, 10],
        ylabel="Daytime free area (m²)",
    )
    for offset, strategy, pattern in [(-0.175, "S0", ""), (0.175, "S2", "///")]:
        c = d.SYMBOLS[strategy][0]
        ax.bar(
            np.arange(2) + offset,
            wide[strategy],
            width=0.31,
            facecolor=c,
            edgecolor="white",
            lw=0.5,
            hatch=pattern,
            label=strategy,
        )
    ax.axhspan(
        orig.activity_area_static_low,
        orig.activity_area_static_high,
        fc=INK,
        alpha=0.20,
    )
    ax.axhline(orig.activity_area_flexible, ls="--", color=INK, lw=1.1)
    ax.grid(axis="y", color=GRID, lw=0.55)
    ax.legend(
        loc="lower center",
        ncol=2,
        bbox_to_anchor=(0.5, 1.0),
        columnspacing=1.3,
        handlelength=1.35,
    )
    p.txt(79, 243, "4 × 3 m envelope", 8.65, True, ha="center")
    p.rect(10, 256, 15, 6, "#C8D1D7")
    p.txt(32, 259, "Published static range", 8.3)
    p.line([(10, 274), (25, 274)], INK, lw=1.05, ls="--")
    p.txt(32, 274, "Published folded value", 8.3)
    order = z.loc[
        [(k, h) for k in ["real_plans", "D3"] for h in wide.index]
    ].reset_index()
    x = np.array([0, 1, 2.8, 3.8])
    ax = p.ax(203, 57, 114, 154)
    ax.set(
        xlim=(0, 1),
        ylim=(4.4, -0.6),
        yticks=x,
        yticklabels=["H1", "H2", "H1", "H2"],
        xticks=[0, 0.5, 1],
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left = np.zeros(4)
    for i, (part, n, c) in enumerate(
        [
            (order.share_negative, "Decreased", RED),
            (order.share_zero, "Unchanged", "#DCE4EA"),
            (1 - order.share_zero - order.share_negative, "Increased", BLUE),
        ]
    ):
        ax.barh(x, part, left=left, height=0.60, color=c)
        left += part.to_numpy()
        p.rect(184, 236 + 15 * i, 13, 7, c)
        p.txt(205, 239.5 + 15 * i, n, 8.45)
    p.txt(260, 41, "Observed plans", 8.7, True, ha="center")
    p.txt(260, 126, "Generated shells", 8.7, True, ha="center")
    ax = p.ax(373, 52, 121, 159)
    ax.set(
        xlim=(-5, 3),
        ylim=(-0.09, 2.12),
        xticks=[-4, -2, 0, 2],
        yticks=[0, 0.5, 1, 1.5, 2],
        xlabel="Free area, S2 − S0 (m²)",
        ylabel="Equivalent-area gain (m²)",
    )
    ax.grid(axis="y", color=GRID, lw=0.55)
    ax.axvline(0, color=MUTED, lw=0.6, ls="--")
    for hh, c in zip(wide.index, [BLUE, RED]):
        block = bridge[bridge.household == hh]
        good = block[block.delta_gain_identified]
        part = block[block.delta_gain_lower_bound_only]
        assert len(good) + len(part) == len(block) == 2109
        ax.scatter(
            good.gain_m2,
            good.delta_ea_m2,
            facecolor=c,
            edgecolor="none",
            alpha=0.45,
            s=11,
            label=hh[:2],
            rasterized=True,
        )
        ax.scatter(
            part.gain_m2,
            part.delta_ea_lower_bound_m2,
            facecolor="none",
            edgecolor=c,
            marker="^",
            s=19,
            alpha=0.80,
            linewidth=0.72,
            rasterized=True,
        )
    ax.legend(
        loc="lower center",
        ncol=2,
        bbox_to_anchor=(0.5, 1.0),
        markerscale=1.45,
        columnspacing=1,
    )
    for i, (name, m) in enumerate([("Identified value", "o"), ("Lower bound", "^")]):
        p.fig.add_artist(
            Line2D(
                [373],
                [259 + i * 15],
                transform=p.trans,
                ls="",
                marker=m,
                ms=5,
                mec=INK,
                mfc="white" if i else INK,
            )
        )
        p.txt(385, 259 + i * 15, name, 8.4)
    p.line([(5, 290), (499, 290)])
    p.txt(
        252,
        305,
        "H1   Single commuter                        H2   Single remote worker",
        9,
        True,
        ha="center",
    )
    return p.fig


def parity():
    data = pd.read_csv(R / "expC/predictions.csv").query("label_status=='identified'")
    metrics = pd.read_csv(R / "expC/metrics.csv")
    p = Sheet(7, 7.14)
    d.key(
        p.fig,
        [
            Line2D([], [], color=c, label=h, marker=m, ls="", ms=5)
            for h, c, m in zip(["H1", "H2", "H3", "H4"], COLORS, "os^D")
        ],
        0.974,
        spacing=1.3,
        x=0.32,
    )
    p.line([(310, 13), (332, 13)], MUTED, lw=0.85, ls="--")
    p.txt(340, 13, "Exact agreement", 8.8)
    for j, (test, title) in enumerate(
        [
            ("D1_test", "D1 held-out sites"),
            ("D2_external", "D2 transfer"),
            ("D3_external", "D3 transfer"),
        ]
    ):
        p.txt(105 + j * 164, 39, title, 9.65, True, ha="center")
        for i, (target, name) in enumerate(
            [
                ("fci_S0", "Static FCI"),
                ("fci_S2", "Switched FCI"),
                ("saving_m2", "Area gain (m²)"),
            ]
        ):
            top = 54 + i * 141
            ax = p.ax(47 + j * 164, top, 116, 116)
            block = data[(data.test_set == test) & (data.target == target)]
            summary = metrics[
                (metrics.test_set == test)
                & (metrics.target == target)
                & (metrics.model == "gnn_graph")
            ]
            assert len(block) == summary.n_evaluated.sum() > 0
            ticks = [0, 0.5, 1] if i != 2 else [0, 6, 12, 18, 24]
            lim = (-0.04, 1.04) if i != 2 else (-1, 25)
            ax.set(xlim=lim, ylim=lim, xticks=ticks, yticks=ticks)
            ax.grid(color=GRID, lw=0.4)
            ax.plot(lim, lim, lw=0.9, c=MUTED, ls="--")
            ax.tick_params(length=2.5, pad=2.6)
            if j == 0:
                ax.set_ylabel("Predicted " + name[0].lower() + name[1:], fontsize=8.8)
            for hh, c, m in zip(g.HOUSEHOLDS, COLORS, "os^D"):
                a = block[block.household == hh]
                ax.scatter(
                    a.y_true,
                    a.y_pred_gnn_graph,
                    s=8.6,
                    marker=m,
                    alpha=0.28,
                    edgecolor="none",
                    color=c,
                    rasterized=True,
                )
    p.txt(
        252,
        486,
        "Solver result on the same scale as the prediction",
        9.3,
        True,
        ha="center",
    )
    p.txt(
        252,
        505,
        "H1   Commuter          H2   Remote worker          H3   Couple          H4   Parent and child",
        8.75,
        ha="center",
    )
    return p.fig


def main(out, select):
    out.mkdir(parents=True, exist_ok=True)
    d.style()
    plt.rcParams.update({"hatch.linewidth": 0.48})
    for code, draw in [
        ("S1", lambda: homes(out)),
        ("S2A", lambda: views(10)),
        ("S2B", lambda: views(30)),
        ("S3", benchmark),
        ("S4A", lambda: sensitivity(False)),
        ("S4B", lambda: sensitivity(True)),
        ("S5", lambda: kits(out)),
        ("S6", rooms),
        ("S7", parity),
    ]:
        if code[1] in select:
            save(draw(), out, code)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--select", default="1234567")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not args.dry_run:
        main(args.out, args.select)
