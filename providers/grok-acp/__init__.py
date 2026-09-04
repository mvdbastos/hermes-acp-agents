"""SpaceXAI Grok Build as an out-of-tree Hermes ACP provider.

Grok Build owns authentication and inference. Hermes only launches the
documented ``grok agent stdio`` transport through its external-process
provider seam.
"""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class GrokACPProfile(ProviderProfile):
    """Grok Build ACP - external process, no REST model endpoint."""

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
        """Model selection and discovery are delegated to Grok Build."""
        return None


grok_acp = GrokACPProfile(
    name="grok-acp",
    aliases=("xai-grok-acp", "grok-build-acp"),
    api_mode="chat_completions",
    display_name="Grok Build ACP",
    description="Grok Build over its official ACP mode; reuses Grok login",
    env_vars=(),
    base_url="acp://grok",
    auth_type="external_process",
    process_command="grok",
    process_args=("agent", "stdio"),
    process_command_env_vars=("HERMES_GROK_ACP_COMMAND",),
    process_args_env_var="HERMES_GROK_ACP_ARGS",
    fallback_models=("grok-acp",),
)

register_provider(grok_acp)
