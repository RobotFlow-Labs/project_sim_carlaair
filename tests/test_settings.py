from __future__ import annotations

from anima_sim_carlaair.runtime_ports import RuntimePortMap
from anima_sim_carlaair.settings import ENV_PREFIX, ModuleSettings, load_settings


def test_package_name_matches_module(module_settings: ModuleSettings):
    assert module_settings.package_name == "anima_sim_carlaair"
    assert module_settings.module_name == "SIM-CARLAAIR"


def test_default_ports(port_map: dict[str, int], module_settings: ModuleSettings):
    assert port_map == {"carla_rpc": 2000, "carla_stream": 2001, "airsim_rpc": 41451}
    assert module_settings.ports == RuntimePortMap(2000, 2001, 41451)


def test_settings_load_from_toml(module_settings: ModuleSettings):
    assert module_settings.python_version == "3.11"
    assert module_settings.paper_pdf.is_file()
    assert module_settings.reference_repo_root.is_dir()


def test_env_overrides_toml(monkeypatch):
    monkeypatch.setenv(f"{ENV_PREFIX}CARLA_RPC_PORT", "2100")
    monkeypatch.setenv(f"{ENV_PREFIX}COMPUTE_BACKEND", "cuda")
    settings = load_settings()
    assert settings.carla_rpc_port == 2100
    assert settings.compute_backend == "cuda"
