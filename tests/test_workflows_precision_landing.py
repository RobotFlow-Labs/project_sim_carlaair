from __future__ import annotations

from anima_sim_carlaair.core.world_bridge import JointWorldBridge
from anima_sim_carlaair.workflows.precision_landing import run as run_precision_landing
from anima_sim_carlaair.workflows.vln_vla import run as run_vln_vla


def test_precision_landing_returns_metric():
    bridge = JointWorldBridge(None, None)
    result = run_precision_landing(bridge, {})
    assert result["workflow"] == "W1"
    assert "final_horizontal_error_m" in result
    assert result["within_tolerance"] is True


def test_vln_vla_returns_dataset_metadata():
    bridge = JointWorldBridge(None, None)
    result = run_vln_vla(bridge, {"episodes": 2})
    assert result["workflow"] == "W2"
    assert result["records"] == 2
