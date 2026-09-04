"""Offline, credential-blind readiness check for the provider pack.

The checker parses declarative provider profiles and resolves executable names.
It never launches a provider, reads a credential store, or uses the network.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent
PROVIDERS_DIR = REPO_ROOT / "providers"
CONTRACTS: dict[str, dict[str, Any]] = {
    "claude-acp": {
        "command": "claude-agent-acp",
        "args": (),
        "command_env": ("HERMES_CLAUDE_ACP_COMMAND",),
        "args_env": "HERMES_CLAUDE_ACP_ARGS",
        "login": "Claude Code Pro/Max or another Claude Agent-supported method",
    },
    "codex-acp": {
        "command": "codex-acp",
        "args": (),
        "command_env": ("HERMES_CODEX_ACP_COMMAND",),
        "args_env": "HERMES_CODEX_ACP_ARGS",
        "login": "ChatGPT subscription or another Codex-supported method",
    },
    "copilot-acp": {
        "command": "copilot",
        "args": ("--acp", "--stdio"),
        "command_env": ("HERMES_COPILOT_ACP_COMMAND", "COPILOT_CLI_PATH"),
        "args_env": "HERMES_COPILOT_ACP_ARGS",
        "login": "GitHub Copilot OAuth",
    },
    "gemini-acp": {
        "command": "gemini",
        "args": ("--acp",),
        "command_env": ("HERMES_GEMINI_ACP_COMMAND",),
        "args_env": "HERMES_GEMINI_ACP_ARGS",
        "login": "A Gemini CLI method permitted for third-party ACP use",
    },
    "grok-acp": {
        "command": "grok",
        "args": ("agent", "stdio"),
        "command_env": ("HERMES_GROK_ACP_COMMAND",),
        "args_env": "HERMES_GROK_ACP_ARGS",
        "login": "Grok browser or device-code login",
    },
    "kimi-acp": {
        "command": "kimi",
        "args": ("acp",),
        "command_env": ("HERMES_KIMI_ACP_COMMAND",),
        "args_env": "HERMES_KIMI_ACP_ARGS",
        "login": "Kimi Code OAuth device-code login",
    },
    "qwen-acp": {
        "command": "qwen",
        "args": ("--acp",),
        "command_env": ("HERMES_QWEN_ACP_COMMAND",),
        "args_env": "HERMES_QWEN_ACP_ARGS",
        "login": "A current Qwen Code provider; legacy Qwen OAuth is discontinued",
    },
}


def _literal_keywords(source_path: Path) -> dict[str, Any]:
    tree = ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id.endswith("Profile")
    ]
    if len(calls) != 1:
        raise ValueError("expected one provider profile declaration")
    result: dict[str, Any] = {}
    for keyword in calls[0].keywords:
        if keyword.arg is not None:
            result[keyword.arg] = ast.literal_eval(keyword.value)
    return result


def _available(command: str) -> bool:
    candidate = Path(command).expanduser()
    if candidate.is_absolute() or candidate.parent != Path("."):
        return candidate.is_file()
    return shutil.which(command) is not None


def _inspect(name: str) -> dict[str, Any]:
    expected = CONTRACTS[name]
    source_path = PROVIDERS_DIR / name / "__init__.py"
    manifest_path = PROVIDERS_DIR / name / "plugin.yaml"
    problems: list[str] = []
    values: dict[str, Any] = {}
    try:
        values = _literal_keywords(source_path)
    except (OSError, SyntaxError, ValueError) as exc:
        problems.append(f"profile_parse:{type(exc).__name__}")

    checks = {
        "name": name,
        "auth_type": "external_process",
        "base_url": f"acp://{name.removesuffix('-acp')}",
        "env_vars": (),
        "process_command": expected["command"],
        "process_args": expected["args"],
        "process_command_env_vars": expected["command_env"],
        "process_args_env_var": expected["args_env"],
        "fallback_models": (name,),
    }
    for field, wanted in checks.items():
        if values.get(field) != wanted:
            problems.append(f"contract:{field}")

    try:
        manifest = manifest_path.read_text(encoding="utf-8")
    except OSError as exc:
        manifest = ""
        problems.append(f"manifest_read:{type(exc).__name__}")
    if f"name: {name}-provider" not in manifest:
        problems.append("manifest:name")
    if "kind: model-provider" not in manifest:
        problems.append("manifest:kind")

    selected_command = expected["command"]
    command_source = "profile"
    for variable in expected["command_env"]:
        override = os.environ.get(variable, "").strip()
        if override:
            selected_command = override
            command_source = variable
            break

    return {
        "provider": name,
        "contract": "pass" if not problems else "fail",
        "contract_findings": problems,
        "command": expected["command"],
        "command_source": command_source,
        "command_available": _available(selected_command),
        "arguments": list(expected["args"]),
        "arguments_overridden": bool(os.environ.get(expected["args_env"], "").strip()),
        "authentication_owner": "provider_cli",
        "authentication_checked": False,
        "login_requirement": expected["login"],
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Offline provider contract and executable readiness check"
    )
    parser.add_argument(
        "--providers",
        help="Comma-separated provider names; default is every profile",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument(
        "--require-commands",
        action="store_true",
        help="Return a non-zero status when a selected executable is unavailable",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    selected = sorted(CONTRACTS)
    if args.providers:
        selected = [item.strip() for item in args.providers.split(",") if item.strip()]
        unknown = sorted(set(selected) - set(CONTRACTS))
        if unknown:
            raise SystemExit(f"unknown provider: {', '.join(unknown)}")

    rows = [_inspect(name) for name in selected]
    payload = {
        "schema": 1,
        "check_mode": "offline_credential_blind",
        "network_used": False,
        "credential_files_read": False,
        "provider_processes_started": False,
        "providers": rows,
        "summary": {
            "selected": len(rows),
            "contracts_passed": sum(row["contract"] == "pass" for row in rows),
            "commands_available": sum(row["command_available"] for row in rows),
        },
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for row in rows:
            command_state = "available" if row["command_available"] else "missing"
            print(
                f"{row['provider']}: contract={row['contract']} command={command_state}"
            )
        print("Authentication was not checked; no credential store was read.")

    contracts_ok = all(row["contract"] == "pass" for row in rows)
    commands_ok = all(row["command_available"] for row in rows)
    return 0 if contracts_ok and (commands_ok or not args.require_commands) else 1


if __name__ == "__main__":
    sys.exit(main())
