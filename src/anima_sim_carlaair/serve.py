"""ANIMA Docker Serving — SIM-CARLAAIR module node."""

from __future__ import annotations

import logging
from typing import Any

from anima_serve.node import AnimaNode

logger = logging.getLogger(__name__)


class SimCarlaAirNode(AnimaNode):
    """SIM-CARLAAIR serving node.

    Implements the AnimaNode interface for Docker-based serving
    with ROS2 (primary) + FastAPI (secondary).

    This is a simulator wrapper, not a neural model. The node exposes:
    - Health/ready endpoints with CARLA-Air runtime status
    - Workflow execution via /predict
    - Benchmark harness via API
    - ROS2 topic publishing (63 topics per paper contract)
    """

    def setup_inference(self) -> None:
        """Initialize the simulator service and ROS2 bridge."""
        from anima_sim_carlaair.api.service import SimulatorService
        from anima_sim_carlaair.ros2.bridge import BridgeConfig, CarlaAirBridge
        from anima_sim_carlaair.settings import ModuleSettings

        try:
            settings = ModuleSettings()
        except Exception:
            settings = ModuleSettings.model_construct(
                module_name="SIM-CARLAAIR",
                codename="SIM-CARLAAIR",
                package_name="anima_sim_carlaair",
                python_version="3.11",
                paper_arxiv="2603.28032",
            )

        self._service = SimulatorService(settings)
        self._bridge = CarlaAirBridge(BridgeConfig(offline=True))
        self._settings = settings

        logger.info(
            "SIM-CARLAAIR node initialized — binary=%s, topics=%d",
            self._service.binary_available,
            self._bridge.topic_count,
        )

    def process(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Run a workflow or return simulator status."""
        action = input_data.get("action", "status")

        if action == "status":
            health = self._service.get_health()
            return health.model_dump()

        if action == "workflow":
            workflow = input_data.get("workflow", "W1")
            config = input_data.get("config", {})
            return self._service.run_workflow(workflow, config)

        if action == "benchmark":
            profiles = input_data.get("profiles", ["idle"])
            return self._service.run_benchmark(
                profiles=profiles,
                warmup_ticks=input_data.get("warmup_ticks", 10),
                measurement_ticks=input_data.get("measurement_ticks", 50),
            )

        return {"error": f"Unknown action: {action}"}

    def get_status(self) -> dict[str, Any]:
        """Return module-specific status."""
        health = self._service.get_health()
        bridge_stats = self._bridge.get_stats()
        return {
            "runtime_status": health.status.value,
            "binary_available": health.binary_available,
            "reference_repo_available": health.reference_repo_available,
            "ros2_topics": bridge_stats["topic_count"],
            "ros2_ticks_published": bridge_stats["tick_count"],
        }
