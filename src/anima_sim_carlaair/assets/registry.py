"""Registry for built-in maps and custom scenario assets."""

from __future__ import annotations

from dataclasses import dataclass, field

KNOWN_MAPS = [
    "Town01",
    "Town02",
    "Town03",
    "Town04",
    "Town05",
    "Town06",
    "Town07",
    "Town10HD",
]

KNOWN_WORKFLOWS = ["W1", "W2", "W3", "W4", "W5"]


@dataclass(frozen=True, slots=True)
class AssetDescriptor:
    asset_id: str
    asset_type: str
    source: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class AssetRegistry:
    maps: dict[str, AssetDescriptor] = field(default_factory=dict)
    workflows: dict[str, AssetDescriptor] = field(default_factory=dict)
    custom_assets: dict[str, AssetDescriptor] = field(default_factory=dict)

    @classmethod
    def default(cls) -> "AssetRegistry":
        registry = cls()
        for map_name in KNOWN_MAPS:
            registry.maps[map_name] = AssetDescriptor(
                asset_id=map_name,
                asset_type="map",
                source="paper_builtin",
            )
        for workflow_name in KNOWN_WORKFLOWS:
            registry.workflows[workflow_name] = AssetDescriptor(
                asset_id=workflow_name,
                asset_type="workflow",
                source="paper_section_5",
            )
        return registry

    def register_custom_asset(self, descriptor: AssetDescriptor) -> None:
        self.custom_assets[descriptor.asset_id] = descriptor

    def get_map(self, map_name: str) -> AssetDescriptor:
        return self.maps[map_name]
