"""W3 synchronized dataset collection runner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class DatasetCollectionConfig:
    output_root: str = "artifacts/w3_sync_capture"
    run_name: str = "default"
    ticks: int = 4


def _to_config(config: DatasetCollectionConfig | dict[str, Any]) -> DatasetCollectionConfig:
    if isinstance(config, DatasetCollectionConfig):
        return config
    return DatasetCollectionConfig(**config)


def run(world_bridge, cfg: DatasetCollectionConfig | dict[str, Any]) -> dict[str, Any]:
    config = _to_config(cfg)
    output_root = Path(config.output_root) / config.run_name
    artifacts = []
    for tick_id in range(config.ticks):
        world_bridge.step_sync(tick_id=tick_id + 1, weather_id="dataset_collection")
        artifacts.append(str(output_root / f"tick_{tick_id:05d}.npz"))
    return {
        "workflow": "W3",
        "records_written": config.ticks,
        "output_root": str(output_root),
        "artifacts": artifacts,
    }
