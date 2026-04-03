"""Command-line entrypoint for SIM-CARLAAIR workflows."""

from __future__ import annotations

import argparse
import json
import tomllib
from pathlib import Path
from typing import Any

from anima_sim_carlaair.core.world_bridge import JointWorldBridge
from anima_sim_carlaair.workflows.cross_view import run as run_cross_view
from anima_sim_carlaair.workflows.dataset_collection import run as run_dataset_collection
from anima_sim_carlaair.workflows.precision_landing import run as run_precision_landing
from anima_sim_carlaair.workflows.vln_vla import run as run_vln_vla

WORKFLOW_RUNNERS = {
    "W1": run_precision_landing,
    "W2": run_vln_vla,
    "W3": run_dataset_collection,
    "W4": run_cross_view,
}


def get_workflow_names() -> list[str]:
    return sorted(WORKFLOW_RUNNERS)


def load_workflow_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("rb") as handle:
        return tomllib.load(handle)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sim-carlaair")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List supported workflow names.")

    run_parser = subparsers.add_parser("run", help="Run or dry-run a workflow config.")
    run_parser.add_argument("workflow", choices=get_workflow_names())
    run_parser.add_argument("--config", required=True, type=Path)
    run_parser.add_argument("--dry-run", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "list":
        print("\n".join(get_workflow_names()))
        return 0

    config = load_workflow_config(args.config)
    runner = WORKFLOW_RUNNERS[args.workflow]
    bridge = JointWorldBridge(ground_client=None, aerial_client=None)

    if args.dry_run:
        print(
            json.dumps(
                {
                    "workflow": args.workflow,
                    "config_path": str(args.config),
                    "config_keys": sorted(config),
                },
                indent=2,
            )
        )
        return 0

    result = runner(bridge, config)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
