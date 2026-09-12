# Changelog

## 2.0.0 - Unreleased

- Migrated every provider from the closed generalized-core registry proposal
  to Hermes' official `ProviderProfile.create_client` external-process seam.
- Added Gemini CLI, Qwen Code, and Kimi Code CLI profiles using their documented
  ACP entry points.
- Added Grok Build using SpaceXAI's documented `grok agent stdio` ACP entry
  point and browser/device-code login owned by the official CLI.
- Added an offline, credential-blind readiness checker that validates every
  declarative contract and resolves executables without launching providers.
- Added provider-scoped command and argument overrides.
- Added non-overwriting Bash and PowerShell installers; bundled Copilot is
  skipped by default.
- Added stock-Hermes discovery/client tests, static credential-boundary checks,
  cross-platform CI, and repository hygiene rules.
- Removed generated Python bytecode that had been committed previously.
