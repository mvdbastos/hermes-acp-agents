"""End-to-end discovery and credential-resolution tests on stock Hermes main."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PROVIDER_NAMES = (
    "claude-acp",
    "codex-acp",
    "gemini-acp",
    "grok-acp",
    "kimi-acp",
    "qwen-acp",
)


def test_plugins_are_discovered_and_build_clients_from_hermes_home(tmp_path):
    hermes_path = Path(os.environ["HERMES_AGENT_PATH"]).resolve()
    provider_home = tmp_path / "hermes-home" / "plugins" / "model-providers"
    provider_home.mkdir(parents=True)
    for provider_name in PROVIDER_NAMES:
        shutil.copytree(
            REPO_ROOT / "providers" / provider_name,
            provider_home / provider_name,
        )

    script = r"""
import json
import os
import sys

from agent.copilot_acp_client import CopilotACPClient
from hermes_cli.auth import resolve_external_process_provider_credentials
from providers import get_provider_profile

names = ("claude-acp", "codex-acp", "gemini-acp", "grok-acp", "kimi-acp", "qwen-acp")
payload = {}
for name in names:
    profile = get_provider_profile(name)
    os.environ[profile.process_command_env_vars[0]] = sys.executable
    credentials = resolve_external_process_provider_credentials(name)
    client = profile.create_client(**credentials)
    assert isinstance(client, CopilotACPClient)
    payload[name] = {
        "auth_type": profile.auth_type,
        "base_url": credentials["base_url"],
        "command_is_python": os.path.samefile(credentials["command"], sys.executable),
        "args": credentials["args"],
        "client_command_is_python": os.path.samefile(client._acp_command, sys.executable),
        "client_args": client._acp_args,
    }
print(json.dumps(payload, sort_keys=True))
"""
    env = os.environ.copy()
    env["HERMES_HOME"] = str(tmp_path / "hermes-home")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = os.pathsep.join(
        part for part in (str(hermes_path), env.get("PYTHONPATH", "")) if part
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    payload = json.loads(completed.stdout)

    assert set(payload) == set(PROVIDER_NAMES)
    for name, item in payload.items():
        assert item["auth_type"] == "external_process"
        assert item["base_url"] == f"acp://{name.removesuffix('-acp')}"
        assert item["command_is_python"]
        assert item["client_command_is_python"]
        assert item["args"] == item["client_args"]
