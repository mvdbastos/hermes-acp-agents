"""Codex CLI's documented adapter as an out-of-tree Hermes ACP provider."""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class _ExplicitEmptyArgs(tuple):
    """A truthy empty argv so the shared ACP client keeps an empty list."""

    def __bool__(self) -> bool:
        return True


class CodexACPProfile(ProviderProfile):
    """Codex CLI ACP - external process, no REST model endpoint."""

    def create_client(self, **client_kwargs: Any) -> Any:
        from agent.copilot_acp_client import CopilotACPClient

        kwargs = dict(client_kwargs)
        if not kwargs.get("args"):
            # CopilotACPClient otherwise treats [] as "not supplied" and falls
            # back to Copilot's --acp --stdio argv. This adapter needs no argv.
            kwargs["acp_args"] = _ExplicitEmptyArgs()
        return CopilotACPClient(**kwargs)

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        return None


codex_acp = CodexACPProfile(
    name="codex-acp",
    aliases=("codex-acp-agent",),
    api_mode="chat_completions",
    display_name="Codex CLI ACP",
    description="Codex CLI through its ACP adapter; reuses Codex CLI login",
    env_vars=(),
    base_url="acp://codex",
    auth_type="external_process",
    process_command="codex-acp",
    process_args=(),
    process_command_env_vars=("HERMES_CODEX_ACP_COMMAND",),
    process_args_env_var="HERMES_CODEX_ACP_ARGS",
    fallback_models=("codex-acp",),
)

register_provider(codex_acp)
