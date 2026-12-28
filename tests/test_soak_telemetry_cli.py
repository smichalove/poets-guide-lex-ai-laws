"""Tests for multi-GPU index and non-CUDA NVML handling in run_wilcoxon_abab_soak.py."""

from __future__ import annotations

import importlib.util
import sys
import threading
from pathlib import Path
from unittest import mock


def _load_soak_module():
    """Dynamically load scripts/run_wilcoxon_abab_soak.py for unit testing."""
    script_path = Path(__file__).resolve().parent.parent / "scripts" / "run_wilcoxon_abab_soak.py"
    spec = importlib.util.spec_from_file_location("run_wilcoxon_abab_soak", script_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_wilcoxon_abab_soak"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_build_nvml_command_modes_and_gpu_index() -> None:
    """Verify --gpu-index propagation and clean None return on non-CUDA / auto-without-ssh."""
    mod = _load_soak_module()

    # Non-CUDA auto mode (no ssh_target) must NOT spawn local nvidia-smi
    assert mod.build_nvml_command(None, gpu_index=0, nvml_mode="auto") is None
    assert mod.build_nvml_command("cuda-host", gpu_index=1, nvml_mode="none") is None

    # Explicit SSH multi-GPU index 1
    ssh_cmd = mod.build_nvml_command("cuda-host", gpu_index=1, nvml_mode="auto")
    assert ssh_cmd is not None
    assert ssh_cmd[0] == "ssh"
    assert "cuda-host" in ssh_cmd
    assert "-i 1" in ssh_cmd[-1]

    # Explicit local mode GPU index 2
    local_cmd = mod.build_nvml_command(None, gpu_index=2, nvml_mode="local")
    assert local_cmd is not None
    assert local_cmd[:3] == ["nvidia-smi", "-i", "2"]


def test_sample_nvml_watts_skips_subprocess_when_none() -> None:
    """Verify sample_nvml_watts never calls subprocess.Popen when nvml_mode resolves to none."""
    mod = _load_soak_module()
    stop_evt = threading.Event()
    samples: list[float] = []
    with mock.patch.object(mod.subprocess, "Popen") as popen_mock:
        mod.sample_nvml_watts(None, stop_evt, samples, gpu_index=0, nvml_mode="auto")
        popen_mock.assert_not_called()
    assert samples == []
