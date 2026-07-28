"""Cursor CLI ACP provider profile + agent registration.

Drives Cursor's agent CLI through its official ACP mode (``cursor-agent
acp``, documented at https://cursor.com/docs/cli/acp) as an external
subprocess. Routing happens in Hermes core's agent/acp_client.py via the
acp://cursor base URL; this plugin only supplies the launch command
(register_acp_agent) and the provider profile (register_provider) core's
generic derivation needs to surface cursor-acp in PROVIDER_REGISTRY, the
CLI --provider flag, CANONICAL_PROVIDERS, and the setup wizard / /model
pickers.

Note: Cursor's ACP agent prefers running tools agent-side (its own shell,
edits in the session cwd, gated by session/request_permission through
Hermes's approval bridge) over Hermes's prompt-injected <tool_call>
emulation. Fine for delegation-style use; see the README table for what
was verified.

Verification status: E2E tested against a live adapter (basic turn +
agent-side execution with a wire-verified session/request_permission
round-trip through the approval bridge) — see the README table.
"""

from providers import register_provider
from providers.base import ProviderProfile

from agent.acp_agent_registry import ACPAgentEntry, register_acp_agent

register_acp_agent("cursor", ACPAgentEntry(
    command="cursor-agent",
    args=("acp",),
    display_name="Cursor CLI",
    install_hint=(
        "Install Cursor CLI: curl https://cursor.com/install -fsS | bash, "
        "then authenticate with `cursor-agent login` (or set CURSOR_API_KEY)."
    ),
))


class ACPSubprocessProfile(ProviderProfile):
    """Cursor CLI ACP — external process, no REST models endpoint."""

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """Model listing is handled by the ACP subprocess."""
        return None


cursor_acp = ACPSubprocessProfile(
    name="cursor-acp",
    aliases=("cursor-agent-acp",),
    api_mode="chat_completions",  # ACP subprocess uses chat_completions routing
    display_name="Cursor CLI ACP",
    description="Cursor CLI ACP (spawns cursor-agent acp; reuses Cursor login)",
    env_vars=("CURSOR_ACP_BASE_URL",),  # credentials are managed by Cursor's own login
    base_url="acp://cursor",  # ACP internal scheme
    auth_type="external_process",
    fallback_models=("cursor-acp",),
    # No native Cursor provider exists in core; core creates a picker row
    # lazily from this profile's display metadata.
    picker_group="",
)

register_provider(cursor_acp)
