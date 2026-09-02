"""Reference copy of Hermes' bundled GitHub Copilot ACP provider.

Current Hermes already bundles this provider. The installer skips this copy by
default so a third-party checkout does not shadow the first-party profile.
"""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class CopilotACPProfile(ProviderProfile):
    """GitHub Copilot ACP - external process, no REST model endpoint."""

    def create_client(self, **client_kwargs: Any) -> Any:
        from agent.copilot_acp_client import CopilotACPClient

        return CopilotACPClient(**client_kwargs)

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        return None


copilot_acp = CopilotACPProfile(
    name="copilot-acp",
    aliases=("github-copilot-acp", "copilot-acp-agent"),
    api_mode="chat_completions",
    display_name="GitHub Copilot ACP",
    description="GitHub Copilot through its official ACP mode",
    env_vars=(),
    base_url="acp://copilot",
    auth_type="external_process",
    process_command="copilot",
    process_args=("--acp", "--stdio"),
    process_command_env_vars=(
        "HERMES_COPILOT_ACP_COMMAND",
        "COPILOT_CLI_PATH",
    ),
    process_args_env_var="HERMES_COPILOT_ACP_ARGS",
    fallback_models=("copilot-acp",),
)

register_provider(copilot_acp)
