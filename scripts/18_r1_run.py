"""Resumable verified production solves. Separate worker groups, no oversubscription."""

import os

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import time
import traceback
from tqdm import tqdm
from fea.io import prepare_cli, start_run, write_json
from fea.geometry.unit import Unit
from r1_production import solve, trial, seed, verify_storage_scale


def run(args):
    root, j = args
    k = j["unit_key"]
    name = j["household"]
    mode = j["kind"]
    dest = root / "cache" / (str(j["id"]) + ".json")
    if dest.exists():
        existing = json.loads(dest.read_text())
        assert existing["job"] == j
        verify_storage_scale(j, existing["rows"])
        return
    d = json.loads(
        (
            root / ("repaired" if mode == "I" else "verified") / (k.replace(":", "_") + ".json")
        ).read_text()
    )
    u = Unit.from_dict(d)
    rows = []
    if mode == "E":

        def success(extra):
            v = Unit.from_dict(trial._resize(d, ((j["nia_m2"] + extra) / j["nia_m2"]) ** 0.5))
            _, logs, *_ = solve(v, name, static=True)
            rows.extend(dict(r, extra=extra) for r in logs)
            return logs[-1]["score"] >= j["target"] - 1e-9

        for high in range(2, 21, 2):
            if success(high):
                low = high - 2
                while high - low > 0.25:
                    mid = (high + low) / 2
                    if success(mid):
                        high = mid
                    else:
                        low = mid
                break
    else:
        _, rows, *_ = solve(u, name, j.get("z", seed), j.get("mult", 1), j.get("label", "base"))
    verify_storage_scale(j, rows)
    write_json(dest, dict(job=j, rows=rows))


if __name__ == "__main__":
    p = prepare_cli(__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--cores", type=int, default=32)
    p.add_argument("--workers", type=int, nargs="+", default=[1, 4])
    p.add_argument("--kinds", default="HCEI")
    a = p.parse_args()
    start_run(a, "18_run")
    jobs = json.loads((a.root / "jobs.json").read_text())
    failures = 0
    for workers in a.workers:
        tasks = [(a.root, j) for j in jobs if j["workers"] == workers and j["kind"] in a.kinds]
        # Dispatch expensive arms early to reduce idle workers near the end.
        # The allocation and seeds remain unchanged. No score enters this order.
        tasks.sort(key=lambda t: (-t[1].get("mult", 1), t[1]["id"]))
        if a.dry_run or not tasks:
            continue
        with ProcessPoolExecutor(max_workers=max(1, min(a.cores, 96) // workers)) as pool:
            pending = {pool.submit(run, t): t[1]["id"] for t in tasks}
            completed = 0
            started_at = time.monotonic()
            for f in tqdm(as_completed(pending), total=len(tasks), mininterval=30):
                try:
                    f.result()
                    completed += 1
                    if completed % 50 == 0 or completed == len(tasks):
                        print(
                            f"workers={workers} done={completed}/{len(tasks)} "
                            f"elapsed={time.monotonic()-started_at:.0f}s failed={failures}",
                            flush=True,
                        )
                except Exception:
                    failures += 1
                    print(pending[f], traceback.format_exc(), flush=True)
    raise SystemExit(bool(failures))
