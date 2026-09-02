"""Kimi Code CLI as an out-of-tree Hermes ACP provider.

Kimi Code owns authentication and inference. Hermes only launches the
documented ``kimi acp`` stdio transport through its external-process provider
seam.
"""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class KimiACPProfile(ProviderProfile):
    """Kimi Code ACP - external process, no REST model endpoint."""

    def create_client(self, **client_kwargs: Any) -> Any:
        """Build Hermes' ACP/OpenAI bridge with this profile's launch data."""
        from agent.copilot_acp_client import CopilotACPClient

        return CopilotACPClient(**client_kwargs)

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """Model selection and discovery are delegated to Kimi Code CLI."""
        return None


kimi_acp = KimiACPProfile(
    name="kimi-acp",
    aliases=("kimi-code-acp", "kimi-cli-acp"),
    api_mode="chat_completions",
    display_name="Kimi Code CLI ACP",
    description="Kimi Code CLI over its official ACP mode; reuses Kimi login",
    env_vars=(),
    base_url="acp://kimi",
    auth_type="external_process",
    process_command="kimi",
    process_args=("acp",),
    process_command_env_vars=("HERMES_KIMI_ACP_COMMAND",),
    process_args_env_var="HERMES_KIMI_ACP_ARGS",
    fallback_models=("kimi-acp",),
)

register_provider(kimi_acp)
