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
| `claude-acp` | `claude-agent-acp` | Claude Code / adapter | Profile discovery, credential resolution, and client construction pass on stock Hermes main; earlier upstream E2E claim not re-run here |
| `codex-acp` | `codex-acp` | Codex CLI / adapter | Profile discovery, credential resolution, and client construction pass; live tool-call E2E not claimed |
| `gemini-acp` | [`gemini --acp`](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/acp-mode.md) | Gemini CLI | Official launch contract and Hermes integration tests pass; live inference not claimed |
| `qwen-acp` | [`qwen --acp`](https://github.com/QwenLM/qwen-code/blob/main/docs/users/integration-jetbrains.md) | Qwen Code | Official launch contract and Hermes integration tests pass; live inference not claimed |
| `kimi-acp` | [`kimi acp`](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/reference/kimi-command.md) | Kimi Code CLI | Official launch contract and Hermes integration tests pass; live inference not claimed |
| `copilot-acp` | `copilot --acp --stdio` | GitHub Copilot CLI | Reference copy only; current Hermes bundles the first-party provider |

DeepSeek, Grok/xAI, local Qwen/DeepSeek models, LM Studio, and OpenCode Free
already have more appropriate native Hermes paths. Pi is intentionally absent
because no documented developer ACP/API integration was verified.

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
qwen auth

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

The suite verifies all six manifests and profiles, out-of-tree discovery,
generic credential resolution, construction of the ACP client, exact command
contracts, absence of secret-bearing profile fields, and repository hygiene.
It deliberately does not label mocked or registration-only checks as live
inference success.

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
