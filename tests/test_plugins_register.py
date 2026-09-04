"""Contract tests for all standalone Hermes ACP provider profiles."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
PROVIDERS_DIR = REPO_ROOT / "providers"
CONTRACTS = {
    "claude-acp": {
        "command": "claude-agent-acp",
        "args": (),
        "command_env": ("HERMES_CLAUDE_ACP_COMMAND",),
        "args_env": "HERMES_CLAUDE_ACP_ARGS",
    },
    "codex-acp": {
        "command": "codex-acp",
        "args": (),
        "command_env": ("HERMES_CODEX_ACP_COMMAND",),
        "args_env": "HERMES_CODEX_ACP_ARGS",
    },
    "copilot-acp": {
        "command": "copilot",
        "args": ("--acp", "--stdio"),
        "command_env": ("HERMES_COPILOT_ACP_COMMAND", "COPILOT_CLI_PATH"),
        "args_env": "HERMES_COPILOT_ACP_ARGS",
    },
    "gemini-acp": {
        "command": "gemini",
        "args": ("--acp",),
        "command_env": ("HERMES_GEMINI_ACP_COMMAND",),
        "args_env": "HERMES_GEMINI_ACP_ARGS",
    },
    "grok-acp": {
        "command": "grok",
        "args": ("agent", "stdio"),
        "command_env": ("HERMES_GROK_ACP_COMMAND",),
        "args_env": "HERMES_GROK_ACP_ARGS",
    },
    "kimi-acp": {
        "command": "kimi",
        "args": ("acp",),
        "command_env": ("HERMES_KIMI_ACP_COMMAND",),
        "args_env": "HERMES_KIMI_ACP_ARGS",
    },
    "qwen-acp": {
        "command": "qwen",
        "args": ("--acp",),
        "command_env": ("HERMES_QWEN_ACP_COMMAND",),
        "args_env": "HERMES_QWEN_ACP_ARGS",
    },
}


def _hermes_agent_on_path() -> bool:
    hermes_path = os.environ.get("HERMES_AGENT_PATH", "").strip()
    if hermes_path and hermes_path not in sys.path:
        sys.path.insert(0, hermes_path)
    try:
        import providers  # noqa: F401

        return True
    except ImportError:
        return False


pytestmark = pytest.mark.skipif(
    not _hermes_agent_on_path(),
    reason="set HERMES_AGENT_PATH to a current hermes-agent checkout",
)


def _load_plugin(provider_name: str):
    from providers import get_provider_profile

    source = PROVIDERS_DIR / provider_name / "__init__.py"
    module_name = f"_hermes_acp_agents_test_{provider_name.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(module_name, source)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(module_name, None)
    return get_provider_profile(provider_name)


@pytest.mark.parametrize("provider_name", sorted(CONTRACTS))
def test_profile_uses_the_official_external_process_seam(provider_name):
    from agent.copilot_acp_client import CopilotACPClient

    profile = _load_plugin(provider_name)
    expected = CONTRACTS[provider_name]

    assert profile.auth_type == "external_process"
    assert profile.api_mode == "chat_completions"
    assert profile.base_url == f"acp://{provider_name.removesuffix('-acp')}"
    assert profile.env_vars == ()
    assert profile.process_command == expected["command"]
    assert tuple(profile.process_args) == expected["args"]
    assert tuple(profile.process_command_env_vars) == expected["command_env"]
    assert profile.process_args_env_var == expected["args_env"]
    assert profile.fallback_models == (provider_name,)
    assert profile.fetch_models() is None

    client = profile.create_client(
        api_key=provider_name,
        base_url=profile.base_url,
        command=expected["command"],
        args=list(expected["args"]),
    )
    assert isinstance(client, CopilotACPClient)
    assert client.base_url == profile.base_url
    assert client._acp_command == expected["command"]
    assert tuple(client._acp_args) == expected["args"]
    assert client.HERMES_SKIP_TRANSPORT_WRAP
    assert client.HERMES_SKIP_ASYNC_WRAP


@pytest.mark.parametrize("provider_name", sorted(CONTRACTS))
def test_manifest_routes_to_model_provider_discovery(provider_name):
    manifest = (PROVIDERS_DIR / provider_name / "plugin.yaml").read_text(
        encoding="utf-8"
    )
    assert f"name: {provider_name}-provider" in manifest
    assert "kind: model-provider" in manifest
    assert "version: 2.0.0" in manifest
