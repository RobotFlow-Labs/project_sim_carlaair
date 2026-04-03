from __future__ import annotations

from anima_sim_carlaair.assets.registry import AssetDescriptor, AssetRegistry, KNOWN_MAPS


def test_town10hd_registered():
    assert "Town10HD" in KNOWN_MAPS
    registry = AssetRegistry.default()
    assert registry.get_map("Town10HD").asset_type == "map"


def test_custom_asset_descriptors_can_be_registered():
    registry = AssetRegistry.default()
    descriptor = AssetDescriptor(
        asset_id="custom_uav",
        asset_type="uav",
        source="user_import",
        metadata={"format": "fbx"},
    )
    registry.register_custom_asset(descriptor)
    assert registry.custom_assets["custom_uav"] == descriptor
