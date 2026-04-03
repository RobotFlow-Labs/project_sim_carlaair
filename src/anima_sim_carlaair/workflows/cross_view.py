"""W4 cross-view perception artifact runner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class CrossViewConfig:
    output_root: str = "artifacts/w4_cross_view"
    pair_count: int = 6


def _to_config(config: CrossViewConfig | dict[str, Any]) -> CrossViewConfig:
    if isinstance(config, CrossViewConfig):
        return config
    return CrossViewConfig(**config)


def run(world_bridge, cfg: CrossViewConfig | dict[str, Any]) -> dict[str, Any]:
    config = _to_config(cfg)
    output_root = Path(config.output_root)
    pairs = []
    for pair_id in range(config.pair_count):
        world_bridge.step_sync(tick_id=pair_id + 1, weather_id="cross_view")
        pairs.append(
            {
                "aerial": str(output_root / f"pair_{pair_id:05d}_aerial.png"),
                "ground": str(output_root / f"pair_{pair_id:05d}_ground.png"),
            }
        )
    return {
        "workflow": "W4",
        "pairs_written": config.pair_count,
        "output_root": str(output_root),
        "pairs": pairs,
    }
