"""Gemini CLI ACP provider profile + agent registration.

Drives Gemini CLI through its built-in ACP mode (``gemini
--experimental-acp``) as an external subprocess. Routing happens in Hermes
core's agent/acp_client.py via the acp://gemini base URL; this plugin only
supplies the launch command (register_acp_agent) and the provider profile
(register_provider) core's generic derivation needs to surface gemini-acp
in PROVIDER_REGISTRY, the CLI --provider flag, CANONICAL_PROVIDERS, and the
setup wizard / /model pickers.

Verification status: E2E verified with GEMINI_API_KEY (AI Studio) —
basic turns, Hermes tool-call emulation (side-effect-verified), and a
wire-verified session/request_permission round-trip through the approval
bridge. Individual Google OAuth is dead upstream as of 2026-07-28
("Gemini Code Assist for individuals" sunset in favor of Antigravity;
existing credentials and new sign-ins are both rejected server-side).
Note: the CLI ignores GEMINI_API_KEY while ~/.gemini/settings.json still
selects "oauth-personal" — see the README table.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent

register_acp_agent("gemini", ACPAgentEntry(
    command="gemini",
    args=("--experimental-acp",),
    display_name="Gemini CLI",
    install_hint=(
        "Install Gemini CLI: npm install -g @google/gemini-cli "
        "(requires Google login or GEMINI_API_KEY)."
    ),
))


class ACPSubprocessProfile(ProviderProfile):
    """Gemini CLI ACP — external process, no REST models endpoint."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """Model listing is handled by the ACP subprocess."""
        return None


gemini_acp = ACPSubprocessProfile(
    name="gemini-acp",
    aliases=("gemini-acp-agent",),
    api_mode="chat_completions",  # ACP subprocess uses chat_completions routing
    display_name="Gemini CLI ACP",
    description="Gemini CLI ACP (spawns gemini --experimental-acp; reuses Google login)",
    env_vars=("GEMINI_ACP_BASE_URL",),  # credentials are managed by Gemini CLI's own login
    base_url="acp://gemini",  # ACP internal scheme
    auth_type="external_process",
    fallback_models=("gemini-acp",),
    # Folds under the built-in "Google Gemini" picker row alongside the
    # native gemini provider — see hermes_cli.models.PROVIDER_GROUPS.
    picker_group="google",
)

register_provider(gemini_acp)
