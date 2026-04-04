#!/usr/bin/env python3
"""One-shot production validation — Section 6/7."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Always add scripts/ to path so check_api_compat is importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from anima_sim_carlaair.release import ProductionValidation
from anima_sim_carlaair.ros2.topic_map import get_topic_count
from anima_sim_carlaair.settings import ModuleSettings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate production bundle")
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args()

    try:
        settings = ModuleSettings()
    except Exception:
        settings = None

    validation = ProductionValidation()

    # Mount checks
    validation.validate_mounts(
        binary_root=settings.binary_root if settings else None,
        reference_repo=settings.reference_repo_root if settings else None,
    )

    # API compat (offline)
    from check_api_compat import check_contract_offline

    api_report = check_contract_offline()
    validation.validate_api_compat(
        api_report.pass_count, api_report.total_count, api_report.skip_count
    )

    # ROS2 contract
    validation.validate_ros2_contract(get_topic_count())

    # Limitations
    validation.validate_limitations()

    # Output
    print(validation.to_markdown())
    print(f"\nResult: {validation.pass_count}/{validation.total_count} pass")

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(validation.to_markdown(), encoding="utf-8")
        print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
