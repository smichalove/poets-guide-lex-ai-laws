"""Unit tests for multi-GPU index and non-CUDA NVML handling in run_wilcoxon_abab_soak.py.

Verifies build_nvml_command suppresses nvidia-smi on non-CUDA or disabled hosts,
propagates --gpu-index across local and SSH telemetry commands, and ensures
sample_nvml_watts never spawns a subprocess when NVML telemetry resolves to none.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import importlib.util
import sys
import threading
from pathlib import Path
from types import ModuleType
from unittest import mock


def _load_soak_module() -> ModuleType:
    """Dynamically load scripts/run_wilcoxon_abab_soak.py as a testable Python module.

    Returns:
        ModuleType: Executed module object exposing NVML command and sampling helpers.
    """
    script_path = Path(__file__).resolve().parent.parent / "scripts" / "run_wilcoxon_abab_soak.py"
    spec = importlib.util.spec_from_file_location("run_wilcoxon_abab_soak", script_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_wilcoxon_abab_soak"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_build_nvml_command_modes_and_gpu_index() -> None:
    """Verify build_nvml_command propagates gpu_index and returns None on non-CUDA modes.

    Tests auto-without-ssh and explicit none modes return None, SSH multi-GPU
    invocations embed '-i 1', and local CUDA mode prepends ['nvidia-smi', '-i', '2'].
    """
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
    """Verify sample_nvml_watts skips subprocess.Popen when NVML command resolves to None.

    Patches subprocess.Popen on the dynamically loaded soak module and asserts
    zero process spawns and an empty sample list on non-CUDA auto targets.
    """
    mod = _load_soak_module()
    stop_evt = threading.Event()
    samples: list[float] = []
    with mock.patch.object(mod.subprocess, "Popen") as popen_mock:
        mod.sample_nvml_watts(None, stop_evt, samples, gpu_index=0, nvml_mode="auto")
        popen_mock.assert_not_called()
    assert samples == []


def test_persistent_nvml_monitor_slices_windows_without_subprocess_when_none() -> None:
    """Verify PersistentNvmlMonitor stays disabled on non-CUDA and slices timestamped windows."""
    mod = _load_soak_module()
    mon = mod.PersistentNvmlMonitor(None, gpu_index=0, nvml_mode="none")
    assert mon.enabled is False
    assert mon.start() is False
    mon._samples = [(10.0, 110.0), (10.1, 145.0), (10.2, 160.0), (10.5, 90.0)]
    assert mon.slice_watts(10.05, 10.25) == [145.0, 160.0]
    # Sub-100ms fast burst between ticks falls back to nearest sample within 250ms
    assert mon.slice_watts(10.22, 10.28) == [160.0]
    mon.close()
