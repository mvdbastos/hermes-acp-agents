"""Qwen Code as an out-of-tree Hermes ACP provider.

Qwen Code owns authentication and inference. Hermes only launches the
documented ``qwen --acp`` stdio transport through its external-process
provider seam.
"""

from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class QwenACPProfile(ProviderProfile):
    """Qwen Code ACP - external process, no REST model endpoint."""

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
        """Model selection and discovery are delegated to Qwen Code."""
        return None


qwen_acp = QwenACPProfile(
    name="qwen-acp",
    aliases=("qwen-code-acp", "qwen-cli-acp"),
    api_mode="chat_completions",
    display_name="Qwen Code ACP",
    description="Qwen Code over its official ACP mode; reuses Qwen Code login",
    env_vars=(),
    base_url="acp://qwen",
    auth_type="external_process",
    process_command="qwen",
    process_args=("--acp",),
    process_command_env_vars=("HERMES_QWEN_ACP_COMMAND",),
    process_args_env_var="HERMES_QWEN_ACP_ARGS",
    fallback_models=("qwen-acp",),
)

register_provider(qwen_acp)
