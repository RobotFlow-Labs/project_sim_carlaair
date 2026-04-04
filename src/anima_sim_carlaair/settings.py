"""Settings and path resolution for the SIM-CARLAAIR module."""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .runtime_ports import RuntimePortMap

ENV_PREFIX = "ANIMA_SIM_CARLAAIR_"
DEFAULT_PAPER_FILENAME = "2603.28032_CARLA-Air.pdf"


def discover_project_root(start: Path | None = None) -> Path:
    """Find the module root from a starting path or this file."""

    anchor = start or Path(__file__).resolve()
    for candidate in (anchor, *anchor.parents):
        if (candidate / "pyproject.toml").exists() and (candidate / "AGENTS.md").exists():
            return candidate.resolve()
    raise FileNotFoundError("Unable to locate project root from current module path.")


def _resolve_path(value: Path | str | None, project_root: Path) -> Path | None:
    if value in (None, ""):
        return None
    path = value if isinstance(value, Path) else Path(value)
    return path.resolve() if path.is_absolute() else (project_root / path).resolve()


def _flatten_toml_config(document: Mapping[str, Any]) -> dict[str, Any]:
    module = document.get("module", {})
    paths = document.get("paths", {})
    runtime = document.get("runtime", {})
    ports = runtime.get("ports", {})
    compute = document.get("compute", {})

    flattened: dict[str, Any] = {
        "module_name": module.get("name"),
        "codename": module.get("codename"),
        "package_name": module.get("package"),
        "python_version": module.get("python_version"),
        "paper_arxiv": module.get("paper_arxiv"),
        "paper_pdf": paths.get("paper_pdf"),
        "reference_repo_root": paths.get("reference_repo_root"),
        "binary_root": paths.get("binary_root"),
        "shared_data_root": paths.get("shared_data_root"),
        "compute_backend": compute.get("backend"),
        "carla_rpc_port": ports.get("carla_rpc"),
        "carla_stream_port": ports.get("carla_stream"),
        "airsim_rpc_port": ports.get("airsim_rpc"),
    }
    return {key: value for key, value in flattened.items() if value not in (None, "")}


def _load_toml_payload(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with config_path.open("rb") as handle:
        return _flatten_toml_config(tomllib.load(handle))


def _env_overrides(env: Mapping[str, str]) -> dict[str, Any]:
    names = {
        "module_name": "MODULE_NAME",
        "codename": "CODENAME",
        "package_name": "PACKAGE_NAME",
        "python_version": "PYTHON_VERSION",
        "paper_arxiv": "PAPER_ARXIV",
        "paper_pdf": "PAPER_PDF",
        "reference_repo_root": "REFERENCE_REPO_ROOT",
        "binary_root": "BINARY_ROOT",
        "shared_data_root": "SHARED_DATA_ROOT",
        "compute_backend": "COMPUTE_BACKEND",
        "carla_rpc_port": "CARLA_RPC_PORT",
        "carla_stream_port": "CARLA_STREAM_PORT",
        "airsim_rpc_port": "AIRSIM_RPC_PORT",
    }
    overrides: dict[str, Any] = {}
    for field_name, suffix in names.items():
        key = f"{ENV_PREFIX}{suffix}"
        if key not in env or env[key] == "":
            continue
        value: Any = env[key]
        if field_name.endswith("_port"):
            value = int(value)
        overrides[field_name] = value
    return overrides


class ModuleSettings(BaseSettings):
    """Resolved runtime settings for local and remote CARLA-Air usage."""

    model_config = SettingsConfigDict(env_prefix=ENV_PREFIX, extra="ignore")

    module_name: str = "SIM-CARLAAIR"
    codename: str = "SIM-CARLAAIR"
    package_name: str = "anima_sim_carlaair"
    python_version: str = "3.11"
    paper_arxiv: str = "2603.28032"
    project_root: Path = Field(default_factory=discover_project_root)
    config_path: Path | None = None
    paper_pdf: Path = Field(
        default_factory=lambda: discover_project_root() / "papers" / DEFAULT_PAPER_FILENAME
    )
    reference_repo_root: Path = Field(
        default_factory=lambda: discover_project_root() / "repositories" / "CarlaAir"
    )
    binary_root: Path | None = None
    shared_data_root: Path = Path("/Volumes/AIFlowDev/RobotFlowLabs")
    compute_backend: str = "auto"
    carla_rpc_port: int = 2000
    carla_stream_port: int = 2001
    airsim_rpc_port: int = 41451

    @model_validator(mode="after")
    def _normalize(self) -> "ModuleSettings":
        project_root = self.project_root.resolve()
        self.project_root = project_root
        self.config_path = _resolve_path(self.config_path, project_root)
        self.paper_pdf = _resolve_path(self.paper_pdf, project_root)
        self.reference_repo_root = _resolve_path(self.reference_repo_root, project_root)
        self.binary_root = _resolve_path(self.binary_root, project_root)
        self.shared_data_root = _resolve_path(self.shared_data_root, project_root)

        if not self.paper_pdf or not self.paper_pdf.is_file():
            raise ValueError(f"Paper PDF is missing: {self.paper_pdf}")
        if not self.reference_repo_root or not self.reference_repo_root.is_dir():
            raise ValueError(f"Reference repo root is missing: {self.reference_repo_root}")
        if self.binary_root is not None and not self.binary_root.exists():
            raise ValueError(
                f"Binary root does not exist: {self.binary_root}. "
                f"Set {ENV_PREFIX}BINARY_ROOT to a valid prebuilt runtime."
            )
        return self

    @property
    def ports(self) -> RuntimePortMap:
        return RuntimePortMap(
            carla_rpc=self.carla_rpc_port,
            carla_stream=self.carla_stream_port,
            airsim_rpc=self.airsim_rpc_port,
        )

    @property
    def carla_release_source_root(self) -> Path:
        return self.reference_repo_root / "CarlaAir_Release" / "source"

    @property
    def binary_candidates(self) -> tuple[Path, ...]:
        if self.binary_root is None:
            return ()
        return (
            self.binary_root / "CarlaAir.sh",
            self.binary_root / "CarlaUE4.sh",
            self.binary_root / "CarlaUE4" / "Binaries" / "Linux" / "CarlaUE4-Linux-Shipping",
        )

    @classmethod
    def from_toml(
        cls,
        config_path: Path | None = None,
        *,
        env: Mapping[str, str] | None = None,
    ) -> "ModuleSettings":
        project_root = discover_project_root(config_path.parent if config_path else None)
        resolved_config_path = (config_path or project_root / "configs" / "default.toml").resolve()
        payload = _load_toml_payload(resolved_config_path)
        payload["project_root"] = project_root
        payload["config_path"] = resolved_config_path
        payload.update(_env_overrides(env or os.environ))
        return cls.model_validate(payload)


def load_settings(
    config_path: Path | None = None,
    *,
    env: Mapping[str, str] | None = None,
) -> ModuleSettings:
    """Load settings from TOML first, then apply environment overrides."""

    return ModuleSettings.from_toml(config_path=config_path, env=env)
