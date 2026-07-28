"""Qwen Code ACP provider profile + agent registration.

Drives Qwen Code through its built-in ACP mode (``qwen
--experimental-acp``) as an external subprocess. Routing happens in Hermes
core's agent/acp_client.py via the acp://qwen base URL; this plugin only
supplies the launch command (register_acp_agent) and the provider profile
(register_provider) core's generic derivation needs to surface qwen-acp in
PROVIDER_REGISTRY, the CLI --provider flag, CANONICAL_PROVIDERS, and the
setup wizard / /model pickers.

Verification status: see the README table.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent

register_acp_agent("qwen", ACPAgentEntry(
    command="qwen",
    args=("--experimental-acp",),
    display_name="Qwen Code",
    install_hint=(
        "Install Qwen Code: npm install -g @qwen-code/qwen-code "
        "(requires Qwen login or an API key)."
    ),
))


class ACPSubprocessProfile(ProviderProfile):
    """Qwen Code ACP — external process, no REST models endpoint."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """Model listing is handled by the ACP subprocess."""
        return None


qwen_acp = ACPSubprocessProfile(
    name="qwen-acp",
    aliases=("qwen-acp-agent",),
    api_mode="chat_completions",  # ACP subprocess uses chat_completions routing
    display_name="Qwen Code ACP",
    description="Qwen Code ACP (spawns qwen --experimental-acp; reuses Qwen login)",
    env_vars=("QWEN_ACP_BASE_URL",),  # credentials are managed by Qwen Code's own login
    base_url="acp://qwen",  # ACP internal scheme
    auth_type="external_process",
    fallback_models=("qwen-acp",),
    # Folds under the built-in "Qwen" picker row alongside the native
    # alibaba / qwen-oauth providers — see hermes_cli.models.PROVIDER_GROUPS.
    picker_group="qwen",
)

register_provider(qwen_acp)
