"""Doctor diagnostic detectors package."""

from infrastructure.doctor.detectors.registry import (
    DETECTORS,
    DetectorFn,
    detect_codex_startup_config,
    detect_doctor_state_writable,
    detect_lockfile_drift,
    detect_manuscript_config,
    detect_optional_services,
    detect_orphan_output_dirs,
    detect_pre_commit_installed,
    detect_project_structure,
    detect_pycache_clutter,
    detect_python_version,
    detect_run_sh_executable,
    detect_stale_coverage_files,
    detect_uv_available,
    run_detectors,
)

__all__ = [
    "DETECTORS",
    "DetectorFn",
    "run_detectors",
    "detect_doctor_state_writable",
    "detect_uv_available",
    "detect_python_version",
    "detect_run_sh_executable",
    "detect_project_structure",
    "detect_manuscript_config",
    "detect_pycache_clutter",
    "detect_stale_coverage_files",
    "detect_orphan_output_dirs",
    "detect_pre_commit_installed",
    "detect_lockfile_drift",
    "detect_optional_services",
    "detect_codex_startup_config",
]
