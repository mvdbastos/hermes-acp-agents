# hermes-acp-agents

Third-party ACP agent backends for [Hermes Agent](https://github.com/NousResearch/hermes-agent),
kept out of core per the [maintainer standalone-plugin
policy](https://github.com/NousResearch/hermes-agent/issues/5257#issuecomment-5088843393)
(the same policy that closed [#5258](https://github.com/NousResearch/hermes-agent/pull/5258)).

Hermes core ships the generic ACP client (`agent/acp_client.py`), the agent
registry mechanism (`agent/acp_agent_registry.py`), and one built-in agent
(`copilot`, predating this registry). Every other agent — including the ones
in this repo — is a plugin: a `providers/<name>-acp/__init__.py` that calls
`register_acp_agent()` (how to launch the agent's ACP adapter) and
`register_provider()` (the Hermes provider profile: display name, picker
grouping, fallback model hint). Core's auto-derivation (`hermes_cli/auth.py`,
`hermes_cli/models.py`, `hermes_cli/providers.py`) does the rest — no core
edits needed to add an agent.

See [NousResearch/hermes-agent#68222](https://github.com/NousResearch/hermes-agent/pull/68222)
for the core PR this repo depends on, and issue
[#5257](https://github.com/NousResearch/hermes-agent/issues/5257) for the
original generalized-ACP-client proposal.

## Install

```bash
git clone https://github.com/mvdbastos/hermes-acp-agents
cd hermes-acp-agents
./install.sh            # copies providers/*/ into $HERMES_HOME/plugins/model-providers/
./install.sh --link      # symlink instead, for tracking repo updates in place
```

Then install whichever agent's official adapter you want to use (see the
table below), and restart Hermes.

## Supported agents

| Provider | Ships | Spawns | Requires | Status |
|----------|-------|--------|----------|--------|
| `copilot-acp` | this repo (core also bundles it) | `copilot --acp --stdio` | GitHub Copilot CLI + `copilot login` | Maintained in Hermes core; copy here for older installs |
| `claude-acp` | this repo | `claude-agent-acp` (falls back to `claude-code-acp`) | `npm i -g @agentclientprotocol/claude-agent-acp` + Claude Code login (or `ANTHROPIC_API_KEY`) | **E2E verified** — real gateway traffic, MCP tool calls, approval-policy bridging |
| `codex-acp` | this repo | `codex-acp` | `npm i -g @zed-industries/codex-acp` + Codex CLI login (or `OPENAI_API_KEY`) | **E2E verified** — basic turns, Hermes `<tool_call>` emulation (side-effect-verified), wire-verified `session/request_permission` through the approval bridge. Note: adapter 0.16.0's embedded core rejects newer default models; pin one via `HERMES_ACP_CODEX_ARGS='-c model=gpt-5.5'` if prompts fail with `Internal error` |
| `cursor-acp` | this repo | `cursor-agent acp` | [Cursor CLI](https://cursor.com/docs/cli/acp) (`curl https://cursor.com/install -fsS \| bash`) + `cursor-agent login` | **E2E verified** — basic turns; runs tools agent-side with a wire-verified `session/request_permission` round-trip through the approval bridge (prefers its own tools over Hermes `<tool_call>` emulation) |
| `gemini-acp` | this repo | `gemini --experimental-acp` | `npm i -g @google/gemini-cli` + `GEMINI_API_KEY` (AI Studio) | **E2E verified with `GEMINI_API_KEY`** — basic turns, Hermes `<tool_call>` emulation (side-effect-verified), wire-verified `session/request_permission` through the approval bridge. Individual Google OAuth is **dead upstream** as of 2026-07-28 (existing credentials and new sign-ins both rejected — "Gemini Code Assist for individuals" sunset, → antigravity.google). Gotcha: the CLI ignores `GEMINI_API_KEY` while `~/.gemini/settings.json` still has `security.auth.selectedType: "oauth-personal"`; set it to `"gemini-api-key"` |
| `qwen-acp` | this repo | `qwen --experimental-acp` | `npm i -g @qwen-code/qwen-code` + Qwen login | Registers cleanly (smoke test); not yet exercised against a live adapter |

## Wanted

Not yet in this repo — contributions welcome (see `CONTRIBUTING.md`):

- Kiro, KiloCode, OpenCode, Kimi, Cline, Amp, Droid, iFlow

If you run one of these day-to-day, a validated plugin (see the
`claude-acp` entry for the bar) is the fastest path to getting it
supported. Live validation of `qwen-acp` (needs a Qwen login) is also
welcome.

## Usage

```bash
hermes --provider claude-acp --model claude-acp -z "your prompt"
```

Or set as default via `hermes setup` (agents appear nested under their
vendor's provider group — e.g. **Anthropic ▸ Claude Code ACP**), the gateway
`/model` picker, or manually:

```yaml
model:
  provider: "claude-acp"
  default: "claude-acp"
```

Trade-offs vs. native API providers, the `approvals.acp_mode` permission
bridge, and `HERMES_ACP_{NAME}_COMMAND`/`_ARGS` env overrides are documented
in Hermes core's [AI Providers guide](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/integrations/providers.md#acp-agent-backends-claude-code-and-more).

## License

MIT — same as Hermes Agent.
