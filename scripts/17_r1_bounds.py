"""Bound dimension-weighted adequacy and freeze the expert draw."""

import argparse, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
import yaml
from tqdm import tqdm


def _run(path):
    seed = yaml.safe_load(path.read_text())["seed"]
    digest = hashlib.sha256(path.read_bytes() + Path(__file__).read_bytes()).hexdigest()
    rng = np.random.default_rng(seed)
    hk = pd.concat(
        [
            pd.read_csv("results/g3_review/hong_kong/cases.csv"),
            pd.read_csv("results/g3_review_k3/hk_kit_cases.csv"),
        ]
    )
    assert hk.validator_pass.all() and (hk.fciq <= hk.fci + 1e-8).all()
    weights = {"equal": np.ones(6)}
    for i in range(6):
        for f in [0.5, 1.5]:
            w = np.ones(6)
            w[i] = f
            weights[f"dim{i+1}_{f}"] = w
    weights.update(
        {f"draw{i}": w * 6 for i, w in enumerate(rng.dirichlet(np.ones(6), 100))}
    )
    rows = []
    for (h, s), g in tqdm(hk.groupby(["household", "strategy"])):
        loss = (g.fci - g.fciq).clip(lower=0)
        for k, w in weights.items():
            rows.append(
                [
                    h[:2],
                    s,
                    k,
                    *w,
                    (g.fci - w.max() * loss >= 0.95).mean(),
                    (g.fci - w.min() * loss >= 0.95).mean(),
                    digest,
                ]
            )
    pd.DataFrame(
        rows,
        columns="h strategy scenario bed1 bed2 desk_w desk_d table_w table_d lower upper config_hash".split(),
    ).to_csv("results/r1/weight_bounds.csv", index=False)
    sample = sorted(Path("results/layouts/sample").glob("*.png"))
    draw = rng.choice(sample, 10, replace=False)
    pd.DataFrame(dict(sheet=range(1, 11), source=draw, config_hash=digest)).to_csv(
        "results/r1/expert.csv", index=False
    )
    Path("logs/r1_bounds.log").write_text(digest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("config/project.yaml"))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run:
        _run(args.config)
