from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import SimulationEngine
from .model import SimulationConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vanthex-lab",
        description="Run a safe, in-memory malware-behavior simulation."
    )
    parser.add_argument("--hosts", type=int, default=12, help="number of synthetic hosts")
    parser.add_argument("--steps", type=int, default=8, help="maximum simulation ticks")
    parser.add_argument("--spread", type=float, default=0.35, help="synthetic spread probability (0..1)")
    parser.add_argument("--threshold", type=int, default=5, help="defensive detection threshold")
    parser.add_argument("--seed", type=int, default=7, help="random seed for reproducibility")
    parser.add_argument("--report", type=Path, help="optional JSON report output path")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    config = SimulationConfig(
        host_count=args.hosts,
        steps=args.steps,
        spread_probability=args.spread,
        detection_threshold=args.threshold,
        seed=args.seed,
    )
    try:
        report = SimulationEngine(config).run().to_dict()
    except ValueError as exc:
        print(f"configuration error: {exc}")
        return 2

    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.report:
        # Writes only the explicitly selected report file.
        args.report.write_text(rendered + "\n", encoding="utf-8")
        print(f"report written: {args.report}")
    else:
        print(rendered)
    return 0
