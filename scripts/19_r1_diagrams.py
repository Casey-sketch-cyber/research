"""Typeset Figs 1–3 using the archived, validated dwelling and furniture records.

The drawings use the same orthographic projections, coordinates and states as
the layout audit. The plotted inversion is the worked example's actual lookup.
Run from the repository root. The original render files are only used in Fig 3.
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
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle, Patch
from matplotlib import transforms
import numpy as np
import pandas as pd

d = import_module("19_r1_display")
g = import_module("12_make_figures")
INK, MUTED, BLUE, GREEN, GRID = d.INK, d.MUTED, d.BLUE, d.GREEN, d.GRID
LIGHT = "#F0F5F8"
DEEP = "#174E72"
TINT = "#EDF6F3"
WARM = "#FCF3E0"
AMBER = "#8E4D00"
SLOTS = ["night", "day", "dinner"]
STRATS = ["S0", "S1", "S2"]
ST = ["Static", "Form only", "Form + time"]


class Sheet:
    """Position marks in typographic points from the top-left of a figure."""

    def __init__(self, width, height):
        self.fig = plt.figure(figsize=(width, height))
        self.w, self.h = width * 72, height * 72
        self.trans = (
            transforms.Affine2D().scale(1 / self.w, -1 / self.h).translate(0, 1)
            + self.fig.transFigure
        )

    def txt(self, x, y, s, size=8.8, bold=False, color=INK, ha="left", **kw):
        return self.fig.text(
            x,
            y,
            s,
            transform=self.trans,
            ha=ha,
            va="center",
            fontsize=size,
            fontweight="bold" if bold else "normal",
            linespacing=1.2,
            color=color,
            **kw,
        )

    def rect(self, x, y, width, height, fill, ec="none", lw=0.6, **kw):
        self.fig.add_artist(
            Rectangle(
                (x, y),
                width,
                height,
                transform=self.trans,
                facecolor=fill,
                edgecolor=ec,
                lw=lw,
                **kw,
            )
        )

    def line(self, pts, c=GRID, lw=0.65, **kw):
        x, y = zip(*pts)
        self.fig.add_artist(Line2D(x, y, color=c, lw=lw, transform=self.trans, **kw))

    def arrow(self, pts, c=BLUE, lw=1.1):
        if len(pts) > 2:
            self.line(pts[:-1], c, lw)
        self.fig.add_artist(
            FancyArrowPatch(
                *pts[-2:],
                color=c,
                arrowstyle="-|>",
                lw=lw,
                mutation_scale=9,
                shrinkA=0,
                shrinkB=0,
                transform=self.trans,
            )
        )

    def ax(self, x, y, width, height):
        return self.fig.add_axes(
            [x / self.w, 1 - (y + height) / self.h, width / self.w, height / self.h]
        )

    def heading(self, y, letter, title, end=None):
        self.txt(4, y, letter, 11.5, True, BLUE)
        self.txt(22, y, title, 10.7, True)
        if end:
            self.line([(end, y), (self.w - 5, y)])

    def legend(self, y, size=8.25):
        handles = [
            Patch(facecolor=c, label=k.capitalize()) for k, c in g.FUNCTIONS.items()
        ]
        handles.append(
            Patch(facecolor="white", edgecolor=MUTED, hatch="////", label="Stowed")
        )
        self.fig.legend(
            handles=handles,
            ncol=7,
            borderaxespad=0,
            borderpad=0,
            loc="center",
            bbox_to_anchor=(0.5, 1 - y / self.h),
            fontsize=size,
            columnspacing=1.04,
            handlelength=1.13,
            handletextpad=0.36,
            handleheight=0.75,
        )

    def plan(self, x, y, box, data, strategy=None, slot=None, stroke=0.5):
        unit, household, lays, config, production = data
        ax = self.ax(x - box / 2, y - box / 2, box, box)
        g.draw_unit(ax, unit, short=True)
        for line in ax.lines:
            line.set_linewidth(min(1.5, line.get_linewidth() * 0.65))
        for collection in ax.collections:
            collection.set_linewidth(np.minimum(1.5, collection.get_linewidth() * 0.65))
        xmin, ymin, xmax, ymax = unit.interior.union(unit.walls).bounds
        pad = max(xmax - xmin, ymax - ymin) * 0.042
        ax.set(
            xlim=(xmin - pad, xmax + pad),
            ylim=(ymin - pad, ymax + pad),
            title="",
            xlabel="",
            ylabel="",
        )
        ax.axis("off")
        if strategy is not None:
            layout = lays[strategy][0]
            assert slot is not None
            for _, poly, state, fn in g.footprints(
                layout, unit, config, production, household, slot
            ):
                ax.add_patch(
                    Polygon(
                        poly,
                        facecolor=g.FUNCTIONS[fn],
                        edgecolor=INK,
                        linewidth=stroke,
                        alpha=0.88,
                        zorder=3,
                        hatch="////" if state == "stowed" else None,
                    )
                )


def data(out):
    """Verify hashed layout records and the two inverses on the archived reference."""
    cfg = g.load_config(g.CONFIG)
    prod = g.document(g.A / "run.json")["production_settings"]
    sets = {n: (unit, h, l, cfg, prod) for n, unit, h, l in g.accepted_showcases()}
    assert sorted(sets) == [10, 18, 30]
    u, h, _, _, _ = sets[18]
    sol = pd.read_csv(g.A / "solutions.csv", low_memory=False)
    assert (
        len(sol) == 31428
        and sol.validator_pass.all()
        and sol.unit_key.nunique() == 2619
    )
    obs = sol[sol.source != "D3"].unit_key.nunique()
    assert obs == 2109 and sol.household.nunique() == 4
    show = sol[
        sol.unit_key.isin([v[0].unit_key for v in sets.values()]) & (sol.household == h)
    ]
    assert len(show) == 9
    show[
        ["unit_key", "source", "nia_m2", "household", "strategy", "fci_validator", "tb"]
    ].to_csv(out / "Fig1_3_layouts.csv", index=False)
    scores = show[show.unit_key == u.unit_key].set_index("strategy").loc[STRATS]
    switches = []
    layout = sets[18][2]["S2"][0]
    schedule = cfg["households"]["households"][h]["variants"]
    slots = list(layout["items"][0]["states"]["normal"])
    assert slots == ["night", "morning", "day", "evening", "dinner", "leisure"]
    for item in layout["items"]:
        for variant, info in schedule.items():
            states = [item["states"][variant][s] for s in slots]
            changes = sum(a != b for a, b in zip(states, states[1:] + states[:1]))
            effort = (
                cfg["furniture"]["transformable_items"]
                .get(item["type"], {})
                .get("effort", 0)
            )
            switches.append(
                dict(
                    item=item["instance_id"],
                    variant=variant,
                    frequency=info["frequency"],
                    effort=effort,
                    changes=changes,
                    weighted=changes * effort * info["frequency"],
                    **dict(zip(slots, states)),
                )
            )
    sw = pd.DataFrame(switches)
    assert (sw.groupby("variant").changes.sum() == 4).all()
    assert np.isclose(sw.weighted.sum(), scores.loc["S2", "tb"])
    sw.to_csv(out / "Fig1_switches.csv", index=False)

    def subset(filename, pool):
        a = pd.read_csv(g.P1 / filename, low_memory=False)
        a = a[
            (a.household == h)
            & (a.reference_pooling == pool)
            & (a.method == "median_bin_cummax")
        ]
        return a

    curve = subset("f0_curves.csv", "D3").sort_values("area_m2")
    pairs = subset("paired_equivalent_area.csv", "D3")
    ex = pairs[(pairs.unit_key == u.unit_key) & (pairs.pooling == "D3")]
    assert len(ex) == 1 and bool(ex.delta_gain_identified.iat[0])
    ix = ex.iloc[0]
    for col in ["S0", "S2"]:
        ar, f = ix[f"ea_{col}_m2"], scores.loc[col, "fci_validator"]
        assert abs(f - ix[col]) < 1e-7
        assert abs(np.interp(ar, curve.area_m2, curve.fitted_fci_S0) - f) < 1e-7
        assert ar <= curve.loc[curve.fitted_fci_S0 >= f - 1e-10, "area_m2"].min() + 1e-7
    assert abs(ix.ea_S2_m2 - ix.ea_S0_m2 - ix.delta_ea_m2) < 1e-7
    ex.to_csv(out / "Fig1_inversion.csv", index=False)
    curve.to_csv(out / "Fig1_reference.csv", index=False)
    return sets, show, scores, ix, curve


def overview(sets, scores, ex, curve):
    """Fig 1, a worked example on the generated-shell reference curve."""
    p = Sheet(5.2, 8.45)
    p.heading(11, "A", "Dwelling, household and furniture", 205)
    p.plan(29, 49, 49, sets[30])
    p.plan(81, 49, 49, sets[18])
    p.txt(111, 33, "2,619 dwellings", 9.25, True)
    p.txt(111, 49, "2,109 observed plans")
    p.txt(111, 64, "510 generated shells")
    p.line([(214, 24), (214, 73)])
    p.txt(225, 33, "Four household schedules", 9.25, True)
    p.txt(225, 49, "Six time slots over 24 hours")
    p.txt(225, 64, "Static and two-state furniture")
    p.heading(90, "B", "A couple in an 18 m² generated shell", 218)
    p.legend(111)
    xs = [128, 208, 288]
    for x, name, clock in zip(
        xs, ["Night", "Workday", "Dinner"], ["23–07", "09–17", "19–20"]
    ):
        p.txt(x, 134, f"{name}  {clock}", 8.4, True, ha="center")
    p.txt(5, 134, "Strategy", 8.6, True)
    p.txt(351, 134, "FCI", 8.6, True, ha="center")
    for i, (k, title) in enumerate(zip(STRATS, ST)):
        center = 176 + i * 74
        c = DEEP if i == 0 else (AMBER if i == 1 else GREEN)
        p.line([(5, center - 36), (369, center - 36)])
        p.txt(6, center - 12, k, 10.2, True, c)
        p.txt(6, center + 2, title, 9.1, True)
        p.txt(6, center + 17, f"TB = {scores.loc[k,'tb']:.0f}", 8.55, False, MUTED)
        for x, slot in zip(xs, SLOTS):
            p.plan(x, center, 72, sets[18], k, slot)
        p.txt(
            351, center, f"{scores.loc[k,'fci_validator']:.3f}", 9.0, True, c, "center"
        )
    p.heading(376, "C", "Layout search and checks", 167)
    for x, w, title, detail, fill in [
        (5, 100, "CP-SAT search", "Optimize each\nstrategy and case", LIGHT),
        (
            123,
            135,
            "Separate validator code",
            "Bodies, clearances and\n0.60 m access routes",
            TINT,
        ),
        (276, 94, "31,428 layouts", "2,619 dwellings\n× 4 schedules × 3", LIGHT),
    ]:
        p.rect(x, 389, w, 52, fill)
        p.txt(x + w / 2, 401, title, 9.0, True, ha="center")
        p.txt(x + w / 2, 424, detail, 8.35, ha="center")
    for x in [106, 259]:
        p.arrow([(x, 415), (x + 15, 415)])
    p.heading(460, "D", "Reading scores on the static reference curve", 263)
    p.txt(31, 480, "Couple FCI, generated shells", 8.6, True)
    ax = p.ax(33, 494, 151, 83)
    d.base(
        ax, (16.3, 27.35), [17, 19, 21, 23, 25, 27], (0.78, 1.02), [0.80, 0.90, 1.0], 2
    )
    ax.plot(curve.area_m2, curve.fitted_fci_S0, ls="-", color=MUTED, lw=1.3)
    for k, c, m in [("S0", BLUE, "o"), ("S2", GREEN, "^")]:
        a = ex["ea_" + k + "_m2"]
        q = ex[k]
        ax.plot([16.3, a, a], [q, q, 0.78], color=c, ls=(0, (3, 2)), lw=0.9)
        ax.scatter(
            [a],
            [q],
            s=24,
            marker=m,
            facecolor="white" if k == "S0" else c,
            edgecolor=c,
            linewidth=1.2,
            zorder=5,
        )
    p.txt(109, 600, "Reference area (m²)", 8.6, ha="center")
    p.txt(200, 480, "Curve-referenced areas", 9.1, True)
    for j, (k, c, m) in enumerate([("S0", BLUE, "o"), ("S2", GREEN, "^")]):
        y = 498 + 16 * j
        p.fig.add_artist(
            Line2D(
                [204],
                [y],
                transform=p.trans,
                marker=m,
                markersize=5,
                mfc="white" if k == "S0" else c,
                markeredgewidth=1,
                c=c,
                ls="",
            )
        )
        p.txt(213, y, k, 8.75, True, c)
        p.txt(235, y, f"FCI {ex[k]:.3f}", 8.7)
        p.arrow([(283, y), (297, y)], MUTED, 0.8)
        p.txt(307, y, f"{ex['ea_'+k+'_m2']:.2f} m²", 8.8)
    p.rect(199, 526, 169, 21, TINT)
    p.txt(205, 536.5, f"Equivalent gain   {ex.delta_ea_m2:.2f} m²", 9.1, True, GREEN)
    p.txt(200, 561, "Paired changes in FCI", 9.1, True)
    for j, (title, k1, k0) in enumerate([("Form", "S1", "S0"), ("Time", "S2", "S1")]):
        p.txt(200, 578 + 15 * j, f"{title}   ({k1} − {k0})", 8.6)
        p.txt(361, 578 + 15 * j, f"{ex[k1]-ex[k0]:+.4f}", 8.75, True, ha="right")
    return p.fig


def workflow():
    """Fig 2, joining the data and demand branches and showing cut feedback."""
    p = Sheet(5.2, 8.5)

    def block(x, y, w, h, i, title, lines, color=DEEP, fill=LIGHT):
        p.rect(x, y, w, h, fill, GRID)
        p.rect(x, y, 3.1, h, color)
        p.txt(x + 10, y + 13, str(i), 10.1, True, color)
        p.txt(x + 25, y + 13, title, 9.25, True)
        for j, item in enumerate(lines):
            p.txt(x + 10, y + 29 + 11.4 * j, item, 8.5)

    def connector(x, y, end, txt, side=1):
        p.arrow([(x, y + 1), (x, end - 1)])
        p.txt(
            x + side * 9,
            (y + end) / 2,
            txt,
            8.1,
            False,
            MUTED,
            "left" if side == 1 else "right",
        )

    p.txt(5, 10, "Dwelling geometry", 10, True, DEEP)
    p.txt(194, 10, "Household and furniture", 10, True, GREEN)
    block(
        5,
        24,
        176,
        63,
        1,
        "Normalize plans",
        [
            "Swiss Dwellings, ResPlan and",
            "generated shells in metric units",
            "with rooms and service zones.",
        ],
    )
    connector(25, 87, 116, "2,742 plans with net internal area")
    block(
        5,
        116,
        176,
        62,
        2,
        "Screen empty plans",
        [
            "Rasterize at 0.10 m and test",
            "0.60 m access to fixed services",
            "and usable space. Exclude 123.",
        ],
    )
    block(
        194,
        24,
        175,
        154,
        3,
        "Specify demands",
        [
            "Four household schedules",
            "Six slots over 24 hours",
            "Normal and guest days",
        ],
        GREEN,
        TINT,
    )
    p.line([(204, 92), (358, 92)], "#B9D7CE")
    p.txt(204, 106, "Specify the catalogue", 9.2, True)
    for i, t in enumerate(
        [
            "Static and two-state items",
            "Activity and storage capacity",
            "Footprints, clearances and",
            "wall-backing rules",
        ]
    ):
        p.txt(204, 123 + i * 11.5, t, 8.5)
    connector(25, 178, 208, "2,619 walkable plans")
    connector(213, 178, 208, "Demands, items and states")
    block(
        5,
        208,
        364,
        46,
        4,
        "Generate candidate poses",
        ["Keep legal anchors and orientations for each item and state on the plan."],
    )
    connector(25, 254, 277, "Poses, conflicts and slot demands")
    block(
        5,
        277,
        268,
        62,
        5,
        "Optimize with CP-SAT",
        [
            "Maximize served demand, then minimize switching.",
            "Start from a greedy layout and, for S1 or S2,",
            "a validated layout from the previous strategy.",
        ],
    )
    connector(25, 339, 362, "Incumbent layout")
    block(
        5,
        362,
        268,
        61,
        6,
        "Check reachability",
        [
            "Test occupied plans for a continuous route.",
            "Retain the best feasible solution found within",
            "the time and cut limits.",
        ],
    )
    p.arrow([(274, 392), (354, 392), (354, 308), (275, 308)], AMBER, 1.35)
    p.txt(
        311,
        352,
        "Blocked\nroute\n\nAdd an\nexclusion\ncut",
        8.65,
        True,
        AMBER,
        "center",
    )
    connector(25, 423, 447, "Best feasible coordinates and states")
    block(
        5,
        447,
        364,
        51,
        7,
        "Validate and score with separate code",
        [
            "Rebuild footprints, check clearances and paths, and reject invalid layouts.",
            "Compute the functional capacity index (FCI) and transformation burden (TB).",
        ],
        GREEN,
        TINT,
    )
    connector(25, 498, 519, "Paired scores for S0, S1 and S2")
    block(
        5,
        519,
        364,
        41,
        8,
        "Estimate area indices",
        [
            "Invert the static reference curve and fit Firth logistic curves for adequacy."
        ],
    )
    connector(25, 560, 579, "Dwellings, contrasts and supported crossings")
    p.rect(5, 579, 364, 30, DEEP)
    p.txt(15, 594, "9", 10, True, "white")
    p.txt(
        30,
        594,
        "Bootstrap estimates, solver variation and sensitivity analyses",
        9.15,
        True,
        "white",
    )
    return p.fig


def showcase(sets, show):
    """Fig 3, matched plans and archived Blender Cycles views at full width."""
    p = Sheet(7.25, 8.6)
    p.heading(12, "A", "Normal-day arrangements for a couple", 228)
    p.legend(34, 9.1)
    slot_names = ["Night", "Workday", "Dinner"]
    pitch = 50.75
    offset = 84.0
    for j, (s, name) in enumerate(zip(STRATS, ST)):
        mid = offset + (3 * j + 1) * pitch
        p.txt(mid, 57, s + "   " + name, 10, True, ha="center")
        p.line([(mid - 72, 69), (mid + 72, 69)], c=[DEEP, AMBER, GREEN][j], lw=1.35)
        for i, sn in enumerate(slot_names):
            p.txt(mid + (i - 1) * pitch, 81, sn, 8.2, True, ha="center")
    for r, n in enumerate([10, 18, 30]):
        data = sets[n]
        y = 119 + r * 63
        u = data[0]
        p.txt(30, y - 7, u.source, 9.7, True, ha="center")
        p.txt(30, y + 7, f"{u.interior.area:.2f} m²", 8.8, True, ha="center")
        for j, s in enumerate(STRATS):
            for i, slot in enumerate(SLOTS):
                p.plan(offset + (3 * j + i) * pitch, y, 50, data, s, slot, 0.4)
        if r < 2:
            p.line([(6, y + 31), (517, y + 31)])
    p.heading(291, "B", "Matched views of the 18 m² generated shell", 255)
    for i, slot in enumerate(slot_names):
        p.txt(90 + 171 * i, 314, slot, 9.8, True, ha="center")
    unit = sets[18][0]
    for j, (s, st) in enumerate([("S0", "Static"), ("S2", "Form + time")]):
        y = 325 + 150 * j
        a = show[(show.unit_key == unit.unit_key) & (show.strategy == s)].iloc[0]
        p.txt(7, y + 4, f"{s}   {st}", 9.6, True)
        p.txt(
            517,
            y + 4,
            f"FCI {a.fci_validator:.3f}     TB {a.tb:.2f}",
            9.25,
            True,
            ha="right",
        )
        for i, slot in enumerate(SLOTS):
            path = g.RENDERS / "stills" / f"showcase_18_{s}_{slot}.png"
            image = plt.imread(path)
            assert image.shape[:2] == (1800, 2400)
            ax = p.ax(7 + i * 171, y + 14, 166, 124.5)
            ax.imshow(image, interpolation="lanczos")
            ax.axis("off")
    return p.fig


def main(out, select="123"):
    d.style()
    plt.rcParams.update({"hatch.linewidth": 0.45})
    out.mkdir(exist_ok=True, parents=True)
    sets, show, scores, ex, curve = data(out)
    info = []
    for n, draw in enumerate(
        [
            lambda: overview(sets, scores, ex, curve),
            workflow,
            lambda: showcase(sets, show),
        ],
        1,
    ):
        if str(n) not in select:
            continue
        a = d.save(draw(), out, f"Fig{n}", dpi=540 if n == 3 else 600)
        print(a["figure"], a["min_pt"], a["max_pt"], a["bytes"])
        info.append(a)
    (out / "diagrams.json").write_text(
        json.dumps(info, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--select", default="123")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not args.dry_run:
        main(args.out, args.select)
