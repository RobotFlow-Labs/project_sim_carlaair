"""W2 VLN/VLA artifact runner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class VLNVLAConfig:
    output_root: str = "artifacts/w2_vln_vla"
    episodes: int = 3
    route_prompt: str = "Follow the lead vehicle through Town10HD."


def _to_config(config: VLNVLAConfig | dict[str, Any]) -> VLNVLAConfig:
    if isinstance(config, VLNVLAConfig):
        return config
    return VLNVLAConfig(**config)


def run(world_bridge, cfg: VLNVLAConfig | dict[str, Any]) -> dict[str, Any]:
    config = _to_config(cfg)
    output_root = Path(config.output_root)
    world_bridge.step_sync(weather_id="vln_vla")
    return {
        "workflow": "W2",
        "records": config.episodes,
        "output_root": str(output_root),
        "artifact_manifest": [
            str(output_root / f"episode_{idx:03d}.json") for idx in range(config.episodes)
        ],
        "route_prompt": config.route_prompt,
    }
