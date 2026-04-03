"""Canonical runtime ports for CARLA-Air."""

from __future__ import annotations

from dataclasses import dataclass

DEFAULT_CARLA_RPC_PORT = 2000
DEFAULT_CARLA_STREAM_PORT = 2001
DEFAULT_AIRSIM_RPC_PORT = 41451

PORTS = {
    "carla_rpc": DEFAULT_CARLA_RPC_PORT,
    "carla_stream": DEFAULT_CARLA_STREAM_PORT,
    "airsim_rpc": DEFAULT_AIRSIM_RPC_PORT,
}


@dataclass(frozen=True, slots=True)
class RuntimePortMap:
    """Small immutable container reused by tests and launchers."""

    carla_rpc: int = DEFAULT_CARLA_RPC_PORT
    carla_stream: int = DEFAULT_CARLA_STREAM_PORT
    airsim_rpc: int = DEFAULT_AIRSIM_RPC_PORT

    def as_dict(self) -> dict[str, int]:
        return {
            "carla_rpc": self.carla_rpc,
            "carla_stream": self.carla_stream,
            "airsim_rpc": self.airsim_rpc,
        }

    def as_tuple(self) -> tuple[int, int, int]:
        return (self.carla_rpc, self.carla_stream, self.airsim_rpc)
