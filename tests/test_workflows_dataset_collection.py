from __future__ import annotations

from anima_sim_carlaair.core.world_bridge import JointWorldBridge
from anima_sim_carlaair.workflows.cross_view import run as run_cross_view
from anima_sim_carlaair.workflows.dataset_collection import run as run_dataset_collection


def test_dataset_collection_returns_record_count():
    bridge = JointWorldBridge(None, None)
    result = run_dataset_collection(bridge, {"run_name": "city_sync", "ticks": 3})
    assert result["workflow"] == "W3"
    assert result["records_written"] == 3
    assert result["artifacts"][0].endswith("tick_00000.npz")


def test_cross_view_returns_pair_count():
    bridge = JointWorldBridge(None, None)
    result = run_cross_view(bridge, {"pair_count": 2})
    assert result["workflow"] == "W4"
    assert result["pairs_written"] == 2
