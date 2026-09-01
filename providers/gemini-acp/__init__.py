"""Google Gemini CLI ACP provider profile and agent registration.

The official ``@google/gemini-cli`` executable exposes a documented ACP
stdio mode through ``gemini --acp``.  Gemini CLI owns authentication and the
model request; this plugin never reads or forwards its OAuth credentials.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent


register_acp_agent(
    "gemini",
    ACPAgentEntry(
        command="gemini",
        args=("--acp",),
        display_name="Gemini CLI",
        install_hint=(
            "Install the official Gemini CLI: "
            "npm install -g @google/gemini-cli, then sign in with `gemini`."
        ),
    ),
)


class ACPSubprocessProfile(ProviderProfile):
    """Gemini CLI ACP uses the subprocess catalog, not a REST model list."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        return None


gemini_acp = ACPSubprocessProfile(
    name="gemini-acp",
    aliases=("google-gemini-acp", "gemini-cli-acp"),
    api_mode="chat_completions",
    display_name="Gemini CLI ACP",
    description="Gemini CLI over its official ACP mode; reuses Gemini CLI login",
    env_vars=("GEMINI_ACP_BASE_URL",),
    base_url="acp://gemini",
    auth_type="external_process",
    fallback_models=("gemini-acp",),
    picker_group="google",
)

register_provider(gemini_acp)
