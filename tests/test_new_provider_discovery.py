"""Integration test for Hermes user-plugin discovery of the new providers."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
NEW_PROVIDER_NAMES = ("gemini-acp", "qwen-acp", "kimi-acp")


def test_new_providers_are_discovered_from_hermes_home(tmp_path):
    hermes_path = Path(os.environ["HERMES_AGENT_PATH"]).resolve()
    provider_home = tmp_path / "hermes-home" / "plugins" / "model-providers"
    provider_home.mkdir(parents=True)
    for provider_name in NEW_PROVIDER_NAMES:
        shutil.copytree(
            REPO_ROOT / "providers" / provider_name,
            provider_home / provider_name,
        )

    script = """
import json
from agent.acp_agent_registry import resolve_agent_launch
from hermes_cli.auth import PROVIDER_REGISTRY

names = ("gemini-acp", "qwen-acp", "kimi-acp")
print(json.dumps({
    name: {
        "auth_type": PROVIDER_REGISTRY[name].auth_type,
        "base_url": PROVIDER_REGISTRY[name].inference_base_url,
        "launch": resolve_agent_launch(name.removesuffix("-acp")),
    }
    for name in names
}, sort_keys=True))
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
        timeout=30,
    )
    payload = json.loads(completed.stdout)

    assert payload == {
        "gemini-acp": {
            "auth_type": "external_process",
            "base_url": "acp://gemini",
            "launch": ["gemini", ["--acp"]],
        },
        "kimi-acp": {
            "auth_type": "external_process",
            "base_url": "acp://kimi",
            "launch": ["kimi", ["acp"]],
        },
        "qwen-acp": {
            "auth_type": "external_process",
            "base_url": "acp://qwen",
            "launch": ["qwen", ["--acp"]],
        },
    }
