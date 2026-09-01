"""Kimi Code CLI ACP provider profile and agent registration.

Moonshot AI documents ``kimi acp`` as Kimi Code CLI's ACP stdio entry point.
Kimi Code owns its RFC 8628 device-code login and inference request; this
plugin never reads or forwards the resulting credentials.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent


register_acp_agent(
    "kimi",
    ACPAgentEntry(
        command="kimi",
        args=("acp",),
        display_name="Kimi Code CLI",
        install_hint=(
            "Install Kimi Code CLI from https://code.kimi.com/, "
            "then authenticate with `kimi login`."
        ),
    ),
)


class ACPSubprocessProfile(ProviderProfile):
    """Kimi Code ACP uses the subprocess catalog, not a REST model list."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        return None


kimi_acp = ACPSubprocessProfile(
    name="kimi-acp",
    aliases=("kimi-code-acp", "kimi-cli-acp"),
    api_mode="chat_completions",
    display_name="Kimi Code CLI ACP",
    description="Kimi Code CLI over its official ACP mode; reuses Kimi login",
    env_vars=("KIMI_ACP_BASE_URL",),
    base_url="acp://kimi",
    auth_type="external_process",
    fallback_models=("kimi-acp",),
    picker_group="kimi",
)

register_provider(kimi_acp)
