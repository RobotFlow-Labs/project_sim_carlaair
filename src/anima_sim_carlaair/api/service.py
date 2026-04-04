"""Runtime service layer — bridges API requests to simulator workflows."""

from __future__ import annotations

import uuid
from typing import Any

from anima_sim_carlaair.api.models import (
    EnvironmentResponse,
    HealthResponse,
    RuntimeStatus,
)
from anima_sim_carlaair.settings import ModuleSettings


class SimulatorService:
    """Stateful service managing the CARLA-Air runtime lifecycle."""

    def __init__(self, settings: ModuleSettings) -> None:
        self.settings = settings
        self._status = RuntimeStatus.STOPPED

    @property
    def binary_available(self) -> bool:
        if self.settings.binary_root is None:
            return False
        return any(c.exists() for c in self.settings.binary_candidates)

    @property
    def reference_repo_available(self) -> bool:
        return (
            self.settings.reference_repo_root is not None
            and self.settings.reference_repo_root.is_dir()
        )

    def get_health(self) -> HealthResponse:
        status = self._status
        if not self.binary_available and status == RuntimeStatus.STOPPED:
            status = RuntimeStatus.MISSING_BINARY
        return HealthResponse(
            status=status,
            carla_rpc_port=self.settings.carla_rpc_port,
            carla_stream_port=self.settings.carla_stream_port,
            airsim_rpc_port=self.settings.airsim_rpc_port,
            binary_available=self.binary_available,
            reference_repo_available=self.reference_repo_available,
        )

    def get_environment(self) -> EnvironmentResponse:
        available_maps = self._discover_maps()
        return EnvironmentResponse(
            binary_root=str(self.settings.binary_root) if self.settings.binary_root else None,
            reference_repo_root=(
                str(self.settings.reference_repo_root)
                if self.settings.reference_repo_root
                else None
            ),
            dataset_root=(
                str(self.settings.shared_data_root) if self.settings.shared_data_root else None
            ),
            available_maps=available_maps,
            hardware_info=self._get_hardware_info(),
        )

    def run_workflow(self, workflow_name: str, config_overrides: dict[str, Any]) -> dict[str, Any]:
        """Execute a workflow and return results."""
        from anima_sim_carlaair.core.world_bridge import JointWorldBridge

        class _StubClient:
            pass

        bridge = JointWorldBridge(_StubClient(), _StubClient())
        run_id = str(uuid.uuid4())[:8]

        if workflow_name == "W1":
            from anima_sim_carlaair.workflows.precision_landing import run

            result = run(bridge, config_overrides)
        elif workflow_name == "W2":
            from anima_sim_carlaair.workflows.vln_vla import run

            result = run(bridge, config_overrides)
        elif workflow_name == "W3":
            from anima_sim_carlaair.workflows.dataset_collection import run

            result = run(bridge, config_overrides)
        elif workflow_name == "W4":
            from anima_sim_carlaair.workflows.cross_view import run

            result = run(bridge, config_overrides)
        elif workflow_name == "W5":
            from anima_sim_carlaair.workflows.rl_env import CarlaAirRLEnv

            env = CarlaAirRLEnv(bridge)
            obs, info = env.reset()
            result = {"workflow": "W5", "observation_shape": list(obs.shape), "info": info}
        else:
            result = {"error": f"Unknown workflow: {workflow_name}"}

        return {"run_id": run_id, "workflow": workflow_name, "result": result}

    def run_benchmark(
        self, profiles: list[str], warmup_ticks: int, measurement_ticks: int
    ) -> dict[str, Any]:
        """Execute benchmark profiles."""
        import sys

        sys.path.insert(0, str(self.settings.project_root / "scripts"))
        from benchmark_paper_profiles import BenchmarkConfig, run_all_profiles
        from anima_sim_carlaair.core.world_bridge import JointWorldBridge

        class _StubClient:
            pass

        bridge = JointWorldBridge(_StubClient(), _StubClient())
        config = BenchmarkConfig(
            warmup_ticks=warmup_ticks,
            measurement_ticks=measurement_ticks,
            profile_names=profiles,
        )
        results = run_all_profiles(bridge, config)
        run_id = str(uuid.uuid4())[:8]
        return {
            "run_id": run_id,
            "profiles": profiles,
            "results": {r.profile_name: r.to_fps_row() for r in results},
        }

    def _discover_maps(self) -> list[str]:
        default_maps = ["Town01", "Town02", "Town03", "Town04", "Town05", "Town10HD"]
        if self.settings.binary_root is None:
            return default_maps
        maps_dir = self.settings.binary_root / "CarlaUE4" / "Content" / "Carla" / "Maps"
        if maps_dir.is_dir():
            return sorted(p.stem for p in maps_dir.iterdir() if p.is_dir())
        return default_maps

    def _get_hardware_info(self) -> dict[str, Any]:
        info: dict[str, Any] = {}
        try:
            import torch

            if torch.cuda.is_available():
                info["gpu"] = torch.cuda.get_device_name(0)
                info["gpu_count"] = torch.cuda.device_count()
                info["cuda_version"] = torch.version.cuda or "unknown"
        except ImportError:
            info["gpu"] = "torch not available"
        return info
