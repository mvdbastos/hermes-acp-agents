"""Qwen Code ACP provider profile and agent registration.

The official Qwen Code CLI exposes a documented ACP stdio mode through
``qwen --acp``.  Qwen Code owns authentication and inference; this plugin
does not inspect its local credential store or replay OAuth tokens.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent


register_acp_agent(
    "qwen",
    ACPAgentEntry(
        command="qwen",
        args=("--acp",),
        display_name="Qwen Code",
        install_hint=(
            "Install the official Qwen Code CLI: "
            "npm install -g @qwen-code/qwen-code@latest, then run `qwen auth`."
        ),
    ),
)


class ACPSubprocessProfile(ProviderProfile):
    """Qwen Code ACP uses the subprocess catalog, not a REST model list."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        return None


qwen_acp = ACPSubprocessProfile(
    name="qwen-acp",
    aliases=("qwen-code-acp", "qwen-cli-acp"),
    api_mode="chat_completions",
    display_name="Qwen Code ACP",
    description="Qwen Code over its official ACP mode; reuses Qwen Code login",
    env_vars=("QWEN_ACP_BASE_URL",),
    base_url="acp://qwen",
    auth_type="external_process",
    fallback_models=("qwen-acp",),
    picker_group="qwen",
)

register_provider(qwen_acp)
