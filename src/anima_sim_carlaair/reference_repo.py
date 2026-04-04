"""Helpers for validating the vendored CARLA-Air reference repository."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

CARLAAIR_BINARY_URL = "https://huggingface.co/tianlezeng/CarlaAIr-v0.1.7"

REQUIRED_REFERENCE_PATHS = (
    Path("README.md"),
    Path("CarlaAir_Release/source/ARCHITECTURE.md"),
    Path("CarlaAir_Release/source/project_docs/SimWorld_Technical_Document.md"),
    Path("CarlaAir_Release/source/core_source/SimWorldGameMode.cpp"),
    Path("CarlaAir_Release/source/core_source/CarlaGameModeBase.h"),
    Path("CarlaAir_Release/source/core_source/CarlaEpisode.h"),
    Path("CarlaAir_Release/source/core_source/SimModeBase.cpp"),
)

BINARY_MARKERS = (
    Path("CarlaAir.sh"),
    Path("CarlaUE4.sh"),
    Path("CarlaUE4/Binaries/Linux/CarlaUE4-Linux-Shipping"),
)


@dataclass(frozen=True, slots=True)
class ReferenceRepoSummary:
    """Validation report for the source repo and optional binary runtime."""

    root: Path
    required_paths: tuple[Path, ...]
    missing_paths: tuple[Path, ...]
    binary_root: Path | None
    binary_markers: tuple[Path, ...]
    missing_binary_markers: tuple[Path, ...]

    @property
    def exists(self) -> bool:
        return self.root.is_dir()

    @property
    def binary_ok(self) -> bool:
        if self.binary_root is None:
            return True
        if not self.binary_root.exists():
            return False
        return len(self.missing_binary_markers) < len(self.binary_markers)

    @property
    def ok(self) -> bool:
        return self.exists and not self.missing_paths and self.binary_ok

    def actionable_error(self) -> str:
        issues: list[str] = []
        if not self.exists:
            issues.append(f"Reference repo root is missing: {self.root}")
        if self.missing_paths:
            anchors = ", ".join(str(path.relative_to(self.root)) for path in self.missing_paths)
            issues.append(f"Missing required CARLA-Air anchors: {anchors}")
        if self.binary_root is not None and not self.binary_ok:
            issues.append(
                "Binary root is invalid. Point ANIMA_SIM_CARLAAIR_BINARY_ROOT to a prebuilt "
                f"runtime containing one of {', '.join(str(path) for path in self.binary_markers)}. "
                f"Download: {CARLAAIR_BINARY_URL}"
            )
        return " | ".join(issues)


def summarize_reference_repo(root: Path, binary_root: Path | None = None) -> ReferenceRepoSummary:
    """Validate the vendored source tree and optional external runtime binary."""

    resolved_root = root.resolve()
    required_paths = tuple(resolved_root / relative for relative in REQUIRED_REFERENCE_PATHS)
    missing_paths = tuple(path for path in required_paths if not path.exists())

    resolved_binary_root = binary_root.resolve() if binary_root is not None else None
    binary_paths = (
        tuple(resolved_binary_root / relative for relative in BINARY_MARKERS)
        if resolved_binary_root is not None
        else ()
    )
    missing_binary_markers = tuple(path for path in binary_paths if not path.exists())

    return ReferenceRepoSummary(
        root=resolved_root,
        required_paths=required_paths,
        missing_paths=missing_paths,
        binary_root=resolved_binary_root,
        binary_markers=binary_paths,
        missing_binary_markers=missing_binary_markers,
    )


def validate_reference_repo(root: Path, binary_root: Path | None = None) -> ReferenceRepoSummary:
    """Raise an actionable error if the CARLA-Air roots are not usable."""

    summary = summarize_reference_repo(root=root, binary_root=binary_root)
    if not summary.ok:
        raise FileNotFoundError(summary.actionable_error())
    return summary
