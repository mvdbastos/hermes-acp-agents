"""Static policy checks for this clean-room, vendor-documented plugin pack."""

from __future__ import annotations

import ast
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
PROVIDERS_DIR = REPO_ROOT / "providers"
PROVIDER_NAMES = tuple(sorted(path.name for path in PROVIDERS_DIR.glob("*-acp")))
ALLOWED_IMPORTS = {
    "agent.copilot_acp_client",
    "providers",
    "providers.base",
    "typing",
}
FORBIDDEN_IDENTIFIERS = {
    "access_token",
    "bearer",
    "cookie",
    "httpx",
    "playwright",
    "refresh_token",
    "requests",
    "selenium",
    "subprocess",
    "urllib",
}


@pytest.mark.parametrize("provider_name", PROVIDER_NAMES)
def test_provider_is_declarative_and_offline(provider_name):
    source_path = PROVIDERS_DIR / provider_name / "__init__.py"
    source = source_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(source_path))

    imports = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert imports <= ALLOWED_IMPORTS

    identifiers = {
        node.id.lower() for node in ast.walk(tree) if isinstance(node, ast.Name)
    } | {
        node.attr.lower() for node in ast.walk(tree) if isinstance(node, ast.Attribute)
    }
    assert not (FORBIDDEN_IDENTIFIERS & identifiers)
    assert "acp_agent_registry" not in source
    assert "register_acp_agent" not in source


@pytest.mark.parametrize("provider_name", PROVIDER_NAMES)
def test_manifest_and_profile_contain_no_secret_fields(provider_name):
    manifest = (PROVIDERS_DIR / provider_name / "plugin.yaml").read_text(
        encoding="utf-8"
    ).lower()
    source = (PROVIDERS_DIR / provider_name / "__init__.py").read_text(
        encoding="utf-8"
    ).lower()

    assert "kind: model-provider" in manifest
    assert "token:" not in manifest
    assert "secret:" not in manifest
    assert "api_key:" not in manifest
    assert "env_vars=()," in source


def test_repository_does_not_track_generated_python_bytecode():
    tracked = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    generated = {
        path
        for path in tracked
        if "/__pycache__/" in f"/{path}/" or path.endswith(".pyc")
    }
    assert not generated
