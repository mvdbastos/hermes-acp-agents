# Hermes ACP Agents

[فارسی](README.fa.md)

Standalone, third-party model-provider plugins that connect
[Hermes Agent](https://github.com/NousResearch/hermes-agent) to vendor CLIs
through documented [Agent Client Protocol (ACP)](https://agentclientprotocol.com/)
stdio transports.

The vendor CLI remains responsible for sign-in, credential storage, account
policy, and inference. These plugins only describe the executable and arguments
Hermes should launch. They do not read browser cookies, copy OAuth tokens, call
consumer-web endpoints, or bypass subscription, quota, billing, or regional
controls.

## Compatibility

Version 2 targets the official out-of-tree provider seam now present on Hermes
`main` and documented by
[Hermes Agent #101456](https://github.com/NousResearch/hermes-agent/pull/101456):

- `ProviderProfile.create_client(**client_kwargs)` supplies the ACP client;
- `auth_type="external_process"` selects subprocess credential resolution;
- `process_command`, `process_args`, and their environment overrides live in
  the provider profile;
- `$HERMES_HOME/plugins/model-providers/` discovery loads the plugin without a
  Hermes source patch.

This repository no longer depends on the closed generalized-core PR
[#68222](https://github.com/NousResearch/hermes-agent/pull/68222). Use a Hermes
build containing the #101456 seam (at minimum commits `1131b2285` and
`1bd0b8ed4`). A released Hermes version containing those commits has not been
claimed here.

## Providers

| Provider | Process launched | Authentication owner | Verification level |
|---|---|---|---|
| `claude-acp` | `claude-agent-acp` | Claude Code / adapter | Profile discovery, credential resolution, and client construction pass on stock Hermes main; live inference not claimed |
| `codex-acp` | `codex-acp` | Codex CLI / adapter | Profile discovery, credential resolution, and client construction pass; live inference not claimed |
| `gemini-acp` | [`gemini --acp`](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/acp-mode.md) | Gemini CLI | ACP plumbing tests pass; personal-account inference failed in the September 12, 2026 runtime check (see below) |
| `qwen-acp` | [`qwen --acp`](https://github.com/QwenLM/qwen-code/blob/main/docs/users/integration-jetbrains.md) | Qwen Code | Official launch contract and Hermes integration tests pass; legacy Qwen OAuth is discontinued |
| `kimi-acp` | [`kimi acp`](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/reference/kimi-command.md) | Kimi Code CLI | Official launch contract and Hermes integration tests pass; live inference not claimed |
| `grok-acp` | [`grok agent stdio`](https://docs.x.ai/build/cli/reference) | Grok Build | Official launch contract and Hermes integration tests pass; live inference not claimed |
| `copilot-acp` | `copilot --acp --stdio` | GitHub Copilot CLI | Reference copy only; current Hermes bundles the first-party provider |

DeepSeek cloud requires an API key, while DeepSeek and Qwen open-weight models
can use Hermes' native local-model path through LM Studio, Ollama, or another
OpenAI-compatible local server. Inflection Pi is intentionally absent because
its documented developer interface requires an API key and no Pi subscription
ACP/CLI path was verified. "Pi Coding Agent" entries in ACP registries refer to
a different, model-agnostic coding agent, not Inflection's Pi assistant.

## No-API-key support matrix

| Requested service | Official keyless route suitable for Hermes | Status in this repository |
|---|---|---|
| Claude | Claude Code Pro/Max login through maintained `claude-agent-acp` | Included; login and live inference remain runtime checks |
| Codex | ChatGPT subscription login through `codex-acp` / Codex App Server | Included; login and live inference remain runtime checks |
| Gemini | Requires an account and CLI combination still accepted by Google; personal AI Pro access is not verified | Profile retained for compatible deployments; not a working personal-subscription guarantee |
| Qwen | A locally hosted open-weight Qwen model | Use native Hermes local-model support; Qwen ACP remains available for current documented Qwen providers |
| Kimi | Kimi Code OAuth device-code login | Included |
| Copilot | GitHub Copilot OAuth | Bundled by Hermes; reference profile included but skipped by default |
| DeepSeek | A locally hosted open-weight DeepSeek model | Use native Hermes local-model support |
| Grok | Grok Build browser or device-code login with official ACP mode | Included as `grok-acp` |
| Inflection Pi | None verified | Not included |

## Gemini account compatibility — September 12, 2026

In a live check, Google consent completed but Gemini CLI 0.56.0 rejected a
personal account with `This client is no longer supported for Gemini Code Assist
for individuals` and directed migration to Antigravity. Successful sign-in and
passing ACP plumbing tests therefore do **not** establish working personal
Google AI Pro inference. Check the official CLI with your account before
selecting this provider; installing this profile cannot repair that rejection.

The official Antigravity CLI 1.2.1 passed a separate local headless smoke test.
That does not make `agy` a replacement for `gemini --acp`: its documented
headless interface is different, and no Antigravity ACP bridge is supplied here.
Do not point `HERMES_GEMINI_ACP_COMMAND` at `agy`, copy OAuth tokens, or interpret
the local smoke test as verification of a particular Pro model in Hermes.

## Install

Clone the repository, then copy or link the provider directories into the
Hermes user-plugin location:

```bash
git clone https://github.com/mvdbastos/hermes-acp-agents.git
cd hermes-acp-agents
./install.sh
```

PowerShell:

```powershell
git clone https://github.com/mvdbastos/hermes-acp-agents.git
Set-Location hermes-acp-agents
./install.ps1
```

The installers skip `copilot-acp` by default because Hermes already bundles
it. Pass `--include-bundled` or `-IncludeBundled` only when intentionally
testing the reference profile. Existing destinations are never overwritten.

Restart Hermes after installation, then verify discovery:

```bash
hermes doctor
```

Install and sign in with the vendor CLI separately. For example:

```bash
npm install -g @google/gemini-cli
gemini

npm install -g @qwen-code/qwen-code@latest
qwen

# Install Grok Build from https://docs.x.ai/build/overview, then on a server:
grok login --device-auth

# Follow https://code.kimi.com/ for Kimi Code CLI, then:
kimi login
```

Select a provider:

```bash
hermes --provider gemini-acp --model gemini-acp -z "Hello"
```

Or configure it:

```yaml
model:
  provider: gemini-acp
  default: gemini-acp
```

## Command overrides

Each profile exposes explicit, provider-scoped overrides:

| Provider | Command override | Argument override |
|---|---|---|
| Claude | `HERMES_CLAUDE_ACP_COMMAND` | `HERMES_CLAUDE_ACP_ARGS` |
| Codex | `HERMES_CODEX_ACP_COMMAND` | `HERMES_CODEX_ACP_ARGS` |
| Gemini | `HERMES_GEMINI_ACP_COMMAND` | `HERMES_GEMINI_ACP_ARGS` |
| Grok | `HERMES_GROK_ACP_COMMAND` | `HERMES_GROK_ACP_ARGS` |
| Kimi | `HERMES_KIMI_ACP_COMMAND` | `HERMES_KIMI_ACP_ARGS` |
| Qwen | `HERMES_QWEN_ACP_COMMAND` | `HERMES_QWEN_ACP_ARGS` |

Arguments are shell-split by Hermes. Do not place credentials in these values.

## Test

Point the suite at a current Hermes checkout containing #101456:

```bash
HERMES_AGENT_PATH=/path/to/hermes-agent \
PYTHONDONTWRITEBYTECODE=1 \
python -m pytest -q
```

The suite verifies all seven manifests and profiles, out-of-tree discovery,
generic credential resolution, construction of the ACP client, exact command
contracts, absence of secret-bearing profile fields, and repository hygiene.
It deliberately does not label mocked or registration-only checks as live
inference success.

For a fast, offline preflight that does not start a provider or inspect login
state:

```bash
python check_readiness.py --json
python check_readiness.py --require-commands
```

Gemini's ACP mode is explicitly intended for IDE and developer-tool clients.
This plugin launches that official process and communicates only over ACP. It
does not expose, copy, or reuse Gemini CLI OAuth data and does not call the
service behind Gemini CLI directly; those distinctions match Google's current
[terms guidance](https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/tos-privacy.md).

## Security and compliance boundary

Only documented vendor CLI/ACP integrations are accepted. The following are
out of scope:

- consumer-web automation, cookie extraction, or session scraping;
- reading a vendor credential store or replaying its tokens elsewhere;
- undocumented endpoints or reverse-engineered protocols;
- identity/header spoofing intended to alter billing classification;
- bypassing payment, quota, subscription, or regional enforcement.

Please report vulnerabilities privately to the repository owner before public
disclosure. Never include credentials, tokens, or private logs in an issue.

## License

MIT. See [LICENSE](LICENSE).
