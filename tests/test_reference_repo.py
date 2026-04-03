from __future__ import annotations

from pathlib import Path

from anima_sim_carlaair.reference_repo import summarize_reference_repo


def test_reference_repo_summary_has_root(reference_repo_root: Path):
    summary = summarize_reference_repo(reference_repo_root)
    assert summary.root == reference_repo_root.resolve()
    assert summary.exists is True


def test_reference_repo_summary_validates_vendored_repo(reference_repo_root: Path):
    summary = summarize_reference_repo(reference_repo_root)
    assert summary.ok is True
    assert summary.missing_paths == ()


def test_missing_binary_root_returns_actionable_error(tmp_path: Path, reference_repo_root: Path):
    missing_binary_root = tmp_path / "CarlaAir-v0.1.7"
    summary = summarize_reference_repo(reference_repo_root, binary_root=missing_binary_root)
    assert summary.binary_ok is False
    assert "ANIMA_SIM_CARLAAIR_BINARY_ROOT" in summary.actionable_error()
