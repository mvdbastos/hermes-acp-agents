# hermes-acp-agents

[فارسی](README.fa.md)

Third-party ACP agent backends for [Hermes Agent](https://github.com/NousResearch/hermes-agent),
kept out of core per the [maintainer standalone-plugin
policy](https://github.com/NousResearch/hermes-agent/issues/5257#issuecomment-5088843393)
(the same policy that closed [#5258](https://github.com/NousResearch/hermes-agent/pull/5258)).

Core PR #68222 introduces the generic ACP client
(`agent/acp_client.py`), agent registry (`agent/acp_agent_registry.py`), and
one built-in registry entry (`copilot`, whose ACP path predates the registry).
On a compatible core, every other agent — including the ones in this repo —
is a plugin: `providers/<name>-acp/__init__.py` calls
`register_acp_agent()` (how to launch the documented ACP entry point) and
`register_provider()` (display name, picker group, and fallback model hint).
The PR's auto-derivation in `hermes_cli/auth.py`, `hermes_cli/models.py`, and
`hermes_cli/providers.py` does the rest without another core edit.

See [NousResearch/hermes-agent#68222](https://github.com/NousResearch/hermes-agent/pull/68222)
for the core PR this repo depends on, and issue
[#5257](https://github.com/NousResearch/hermes-agent/issues/5257) for the
original generalized-ACP-client proposal.

> [!IMPORTANT]
> Compatibility is not available in released Hermes core yet. As of
> 2026-09-01, upstream `main` at `21b2095d` does not contain
> `agent/acp_agent_registry.py`; the generic ACP seam remains in open PR
> [#68222](https://github.com/NousResearch/hermes-agent/pull/68222). These
> plugins are registration-tested against that PR head, but will not load on
> stock `main` until the core seam lands (or a user deliberately runs that PR
> branch).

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
| `codex-acp` | this repo | `codex-acp` | `npm i -g @zed-industries/codex-acp` + Codex CLI login (or `OPENAI_API_KEY`) | Reaches `session/new`, authenticates — not yet exercised with tool calls end-to-end |
| `gemini-acp` | this repo | [`gemini --acp`](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/acp-mode.md) | `npm i -g @google/gemini-cli` + Gemini CLI login | Registration-tested; stable `--acp` flag verified with Gemini CLI 0.56.0; inference E2E not yet claimed |
| `qwen-acp` | this repo | [`qwen --acp`](https://github.com/QwenLM/qwen-code/blob/main/docs/users/integration-jetbrains.md) | `npm i -g @qwen-code/qwen-code@latest` + `qwen auth` | Registration-tested against the documented stable ACP entry point; live inference E2E not yet claimed |
| `kimi-acp` | this repo | [`kimi acp`](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/reference/kimi-command.md) | Kimi Code CLI + `kimi login` | Registration-tested against Moonshot AI's documented ACP entry point; live inference E2E not yet claimed |

## Wanted

Not yet in this repo — contributions welcome (see `CONTRIBUTING.md`):

- Cursor, Kiro, KiloCode, OpenCode, Cline, Amp, Droid, iFlow

Gemini, Qwen, and Kimi are included with honest registration-level status.
Promote a row to **E2E verified** only after a real prompt, tool call,
permission decision, and resumed session have all passed through Hermes.
This branch did not re-test or change the pre-existing Claude, Codex, or
Copilot implementations or their existing status statements.

## Compliance and credential boundary

This repository accepts only documented ACP/CLI integration points. The
vendor CLI or documented adapter remains the process that authenticates and
sends inference requests. Hermes receives ACP messages over stdio; plugins do
not open browser sessions, inspect cookie databases, read vendor credential
files, export OAuth tokens, or replay consumer tokens against private HTTP
endpoints.

Specifically out of scope:

- consumer-web automation or cookie/session scraping;
- extracting a token from one application and injecting it into another;
- identity/header spoofing intended to change a billing classifier;
- bypassing subscription, quota, regional, or payment enforcement;
- undocumented endpoints or reverse-engineered protocols.

No plugin can make a subscription or free tier broader than the vendor's
current terms and account limits. Operators remain responsible for checking
their plan. For DeepSeek, Grok/xAI, local Qwen/DeepSeek models, LM Studio, and
OpenCode Free, prefer Hermes' existing native providers instead of adding an
ACP wrapper. Pi is intentionally absent because no documented developer
ACP/API integration was verified.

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

## Test

The test suite needs the generalized-ACP core branch until #68222 lands:

```bash
HERMES_AGENT_PATH=/path/to/hermes-agent-pr-68222 \
  PYTHONDONTWRITEBYTECODE=1 \
  python -m pytest -q
```

The tests import every plugin, assert the provider profile and ACP launch
registration, verify command/argument/group contracts, and confirm that
the three new external-process profiles declare no API-token environment
variable.

## License

MIT — same as Hermes Agent.
