"""Rebuild the manuscript displays using S1 CSV files only."""

from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _build(root, out):
    out.mkdir(parents=True, exist_ok=True)
    read = lambda name: pd.read_csv(root / (name + ".csv"))
    b = read("bands")
    c = read("curves")
    e = read("effects")
    a = read("agreement")
    w = read("weights")
    t = e.query("mode=='site' and contrast=='total'").merge(
        c.query("method=='max' and width==2")
    )
    t = t[
        [
            "h",
            "mean",
            "lo",
            "hi",
            "holm",
            "identified",
            "conditional",
            "median_lower",
            "mean_lower",
        ]
    ]
    u = (
        a.query("pop=='observed' and strategy=='S2'")
        .pivot(index=["h", "cutoff"], columns="tau", values="agreement")
        .reset_index()
    )
    for i, z in enumerate([t, u], 3):
        z.to_csv(out / f"Table{i}.csv", index=False)
        (out / f"Table{i}.md").write_text(
            z.to_markdown(index=False, floatfmt=".4f", missingval="—").replace(
                "nan", "—"
            ),
            encoding="utf8",
        )
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlelocation": "left",
            "axes.titleweight": "bold",
        }
    )

    def finish(fig, i):
        fig.tight_layout()
        fig.savefig(
            out / f"Fig{i}.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"}
        )
        from PIL import Image
        file=out / f"Fig{i}.tif"
        with Image.open(file) as image:
            rgb=image.convert("RGB")
        rgb.save(file,compression="tiff_lzw",dpi=(600,600))
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(3.45, 6))
    ax.axis("off")
    for j, s in enumerate(
        [
            "Observed plans or generated shells\nNormalize geometry and screen paths",
            "Eligible floor grid + furniture dimensions\nEnumerate positions and legal states",
            "Schedules + strategy + candidate list\nBuild a greedy starting layout",
            "CP-SAT search with incumbent hints\nPropose slot states and assignments",
            "Check collisions, paths and service\nRetain best valid schedule within cap",
            "Paired scores and switching effort\nCompare strategies within each plan",
            "Area curves and sensitivity analyses\nReport support and uncertainty",
        ]
    ):
        y = 0.94 - j * 0.145
        ax.text(
            0.45,
            y,
            s,
            ha="center",
            va="center",
            fontsize=8,
            bbox=dict(boxstyle="round,pad=.48", fc="#edf3f3", ec="#244c52"),
        )
        if j:
            ax.annotate(
                "",
                (0.45, y + 0.048),
                (0.45, y + 0.102),
                arrowprops=dict(arrowstyle="->"),
            )
    ax.plot([0.86, 0.94, 0.94], [0.36, 0.36, 0.505], color="#244c52", lw=1)
    ax.annotate("", (0.85, 0.505), (0.95, 0.505), arrowprops=dict(arrowstyle="->"))
    ax.text(0.965, 0.43, "Path cut", rotation=90, va="center", fontsize=7)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    finish(fig, 1)
    fig, axs = plt.subplots(2, 1, figsize=(3.45, 4.6), sharex=True)
    for ax, (pop, g) in zip(axs, b.groupby("pop")):
        for (h, s), style in zip(g.groupby("h"), ["o-", "s--", "^:", "D-."]):
            ax.plot(range(4), s.delta, style, label=h, color="black", ms=4)
        ax.set(
            title=pop.capitalize(),
            ylabel="Mean S2 − S0",
            ylim=(-0.02, b.delta.max() + 0.04),
        )
    axs[0].legend(ncol=2, fontsize=7)
    axs[1].set_xticks(range(4), ["8–20", "20–30", "30–40", "40–50"])
    axs[1].set_xlabel("Area band (m²)")
    finish(fig, 3)
    fig, axs = plt.subplots(2, 1, figsize=(3.45, 4.9), sharex=True)
    for ax, h in zip(axs, ["H3", "H4"]):
        for (m, g), style in zip(
            c[c.h == h].groupby("method"), ["o-", "s--", "^:", "D-."]
        ):
            ax.plot(g.width, g.conditional, style, label=m, color="black", ms=4)
        ax.set(title=h, ylabel="Conditional median (m²)", xticks=[1, 2, 3, 4])
    axs[0].legend(ncol=2, fontsize=7)
    axs[1].set_xlabel("Bin width (m²)")
    finish(fig, 4)
    fig, ax = plt.subplots(figsize=(3.45, 2.9))
    for (_, r), style in zip(u.iterrows(), ["o-", "s--", "^:", "D-."]):
        ax.plot(range(3), r.iloc[2:], style, label=r.h, color="black", ms=4)
    ax.set(
        xticks=[0, 1, 2],
        xticklabels=["0.90", "0.95", "1.00"],
        ylabel="Agreement share",
        xlabel="Capacity threshold",
        ylim=(0, 1),
    )
    ax.legend(ncol=2, fontsize=7)
    finish(fig, 5)
    fig, ax = plt.subplots(figsize=(3.45, 3.3))
    for (s, g), style in zip(
        w[w.h == "H3"].groupby("strategy"), ["o-", "s--", "^:", "D-.", "x-"]
    ):
        ax.plot(
            g.penalty,
            g.adequate,
            style,
            label={"S2_kit": "Optimized", "S2_larger_kit": "Larger kit"}.get(s, s),
            color="black",
            ms=4,
        )
    ax.set(
        xticks=[0, 0.5, 1, 1.5],
        ylabel="Adequate share",
        xlabel="Quality penalty multiplier",
        ylim=(0, 0.84),
    )
    ax.legend(ncol=2, fontsize=7)
    finish(fig, 6)
    (out / "build.log").write_text(str(t.shape) + str(u.shape))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--config", type=Path, default=Path("results/r1"), help="S1 input directory"
    )
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        _build(args.config, args.out)
