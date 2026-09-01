"""Policy checks for the vendor-documented providers added by this branch."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest


PROVIDERS_DIR = Path(__file__).resolve().parent.parent / "providers"
NEW_PROVIDER_NAMES = ("gemini-acp", "qwen-acp", "kimi-acp")
ALLOWED_IMPORTS = {"agent.acp_agent_registry", "providers", "providers.base"}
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


@pytest.mark.parametrize("provider_name", NEW_PROVIDER_NAMES)
def test_new_provider_is_declarative_and_offline(provider_name):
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


@pytest.mark.parametrize("provider_name", NEW_PROVIDER_NAMES)
def test_new_provider_manifest_has_no_secret_fields(provider_name):
    manifest_path = PROVIDERS_DIR / provider_name / "plugin.yaml"
    manifest = manifest_path.read_text(encoding="utf-8").lower()

    assert "kind: model-provider" in manifest
    assert "token:" not in manifest
    assert "secret:" not in manifest
    assert "api_key:" not in manifest
