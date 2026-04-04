#!/usr/bin/env python3
"""Bundle module + reports into a release artifact."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from anima_sim_carlaair.release import ReleaseManifest
from anima_sim_carlaair.ros2.topic_map import get_topic_count, validate_topic_contract


def main() -> None:
    parser = argparse.ArgumentParser(description="Package CARLA-Air release")
    parser.add_argument("--output-dir", type=str, default="artifacts/release")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Build manifest
    contract = validate_topic_contract()
    manifest = ReleaseManifest(
        ros2_contract_summary={
            "topic_count": get_topic_count(),
            "valid": contract["valid"],
        },
    )

    manifest_path = manifest.save(output_dir / "release_manifest.json")
    print(f"Release manifest: {manifest_path}")

    # HF upload spec
    hf_spec = {
        "repo": "ilessio-aiflowlab/project_sim_carlaair",
        "files": [
            "release_manifest.json",
            "configs/",
            "src/",
        ],
        "private": True,
    }
    hf_path = output_dir / "hf_upload_spec.json"
    hf_path.write_text(json.dumps(hf_spec, indent=2), encoding="utf-8")
    print(f"HF upload spec: {hf_path}")


if __name__ == "__main__":
    main()
