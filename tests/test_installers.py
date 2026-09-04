"""Non-destructive installer checks for Linux/macOS and PowerShell users."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_DEFAULT = {
    "claude-acp",
    "codex-acp",
    "gemini-acp",
    "grok-acp",
    "kimi-acp",
    "qwen-acp",
}


def _usable_bash() -> str | None:
    candidates: list[str] = []
    if os.name == "nt":
        for root_var in ("ProgramFiles", "ProgramFiles(x86)"):
            root = os.environ.get(root_var)
            if root:
                candidates.append(str(Path(root) / "Git" / "bin" / "bash.exe"))
    else:
        discovered = shutil.which("bash")
        if discovered:
            candidates.append(discovered)

    for candidate in candidates:
        if not Path(candidate).is_file():
            continue
        probe = subprocess.run(
            [candidate, "--version"],
            capture_output=True,
            timeout=10,
        )
        if probe.returncode == 0:
            return candidate
    return None


def test_bash_installer_has_valid_syntax():
    bash = _usable_bash()
    if not bash:
        pytest.skip("a usable Bash runtime is not installed")
    subprocess.run(
        [bash, "-n", str(REPO_ROOT / "install.sh")],
        cwd=REPO_ROOT,
        check=True,
        timeout=30,
    )


def test_powershell_installer_copies_without_overwriting(tmp_path):
    powershell = shutil.which("pwsh") or shutil.which("powershell")
    if not powershell:
        pytest.skip("PowerShell is not installed")

    hermes_home = tmp_path / "hermes-home"
    command = [
        powershell,
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(REPO_ROOT / "install.ps1"),
        "-HermesHome",
        str(hermes_home),
    ]
    first = subprocess.run(
        command,
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    target = hermes_home / "plugins" / "model-providers"
    assert {path.name for path in target.iterdir()} == EXPECTED_DEFAULT
    assert "copilot-acp is bundled" in first.stdout

    sentinel = target / "gemini-acp" / "sentinel.txt"
    sentinel.write_text("preserve", encoding="utf-8")
    subprocess.run(
        command,
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert sentinel.read_text(encoding="utf-8") == "preserve"


def test_powershell_installer_can_include_reference_provider(tmp_path):
    powershell = shutil.which("pwsh") or shutil.which("powershell")
    if not powershell:
        pytest.skip("PowerShell is not installed")

    hermes_home = tmp_path / "hermes-home"
    subprocess.run(
        [
            powershell,
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(REPO_ROOT / "install.ps1"),
            "-HermesHome",
            str(hermes_home),
            "-IncludeBundled",
        ],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    target = hermes_home / "plugins" / "model-providers"
    assert {path.name for path in target.iterdir()} == EXPECTED_DEFAULT | {
        "copilot-acp"
    }
