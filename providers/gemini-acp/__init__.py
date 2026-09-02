"""Google Gemini CLI as an out-of-tree Hermes ACP provider.

Gemini CLI owns authentication and inference. Hermes only launches the
documented ``gemini --acp`` stdio transport through its external-process
provider seam.
"""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class GeminiACPProfile(ProviderProfile):
    """Gemini CLI ACP - external process, no REST model endpoint."""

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
        """Model selection and discovery are delegated to Gemini CLI."""
        return None


gemini_acp = GeminiACPProfile(
    name="gemini-acp",
    aliases=("google-gemini-acp", "gemini-cli-acp"),
    api_mode="chat_completions",
    display_name="Gemini CLI ACP",
    description="Gemini CLI over its official ACP mode; reuses Gemini CLI login",
    env_vars=(),
    base_url="acp://gemini",
    auth_type="external_process",
    process_command="gemini",
    process_args=("--acp",),
    process_command_env_vars=("HERMES_GEMINI_ACP_COMMAND",),
    process_args_env_var="HERMES_GEMINI_ACP_ARGS",
    fallback_models=("gemini-acp",),
)

register_provider(gemini_acp)
