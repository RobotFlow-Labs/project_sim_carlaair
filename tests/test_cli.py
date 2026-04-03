from __future__ import annotations

from pathlib import Path

from anima_sim_carlaair.cli import get_workflow_names, load_workflow_config, main


def test_cli_imports():
    assert get_workflow_names() == ["W1", "W2", "W3", "W4"]


def test_cli_dry_run(capsys):
    config_path = Path("configs/workflows/w1_precision_landing.toml")
    exit_code = main(["run", "W1", "--config", str(config_path), "--dry-run"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert '"workflow": "W1"' in captured.out


def test_cli_loads_toml_config():
    config = load_workflow_config(Path("configs/workflows/w3_dataset_collection.toml"))
    assert config["workflow"]["name"] == "W3"
