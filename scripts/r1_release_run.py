"""Common launch checks for operations on a frozen numerical release."""

import argparse
import hashlib
import json
from pathlib import Path
import time


def options(parser: argparse.ArgumentParser, name: str):
    """The derived tables belong to one source configuration."""
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/project.yaml"),
        help="A copy of the source configuration of the released study",
    )
    args = parser.parse_args()
    expected = Path("config/project.yaml").read_bytes().replace(b"\r\n", b"\n")
    if args.config.read_bytes().replace(b"\r\n", b"\n") != expected:
        parser.error("A different study configuration requires new source data")
    if args.dry_run:
        return args
    stamp = dict(
        started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        config_sha256=hashlib.sha256(expected).hexdigest(),
        task=name,
    )
    path = Path("logs") / ("r1_" + name + ".jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf8") as file:
        file.write(json.dumps(stamp, sort_keys=True) + "\n")
    return args
