"""Credential-blind readiness checker tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
CHECKER = REPO_ROOT / "check_readiness.py"


def _run(
    *args: str, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER), *args],
        cwd=REPO_ROOT,
        env=env,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_checker_validates_every_profile_without_authentication():
    payload = json.loads(_run("--json").stdout)

    assert payload["check_mode"] == "offline_credential_blind"
    assert payload["network_used"] is False
    assert payload["credential_files_read"] is False
    assert payload["provider_processes_started"] is False
    assert payload["summary"]["selected"] == 7
    assert payload["summary"]["contracts_passed"] == 7
    assert {row["provider"] for row in payload["providers"]} == {
        "claude-acp",
        "codex-acp",
        "copilot-acp",
        "gemini-acp",
        "grok-acp",
        "kimi-acp",
        "qwen-acp",
    }
    assert all(row["authentication_checked"] is False for row in payload["providers"])


def test_checker_honors_a_command_override_without_exposing_its_value():
    env = os.environ.copy()
    env["HERMES_GROK_ACP_COMMAND"] = sys.executable
    payload = json.loads(_run("--providers", "grok-acp", "--json", env=env).stdout)
    row = payload["providers"][0]

    assert row["command_source"] == "HERMES_GROK_ACP_COMMAND"
    assert row["command_available"] is True
    assert sys.executable not in json.dumps(payload)
