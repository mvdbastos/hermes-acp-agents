# Security policy

## Supported code

Only the current default branch and the latest tagged release receive fixes.
This repository contains integration profiles, not vendor credentials or a
credential broker.

## Reporting a vulnerability

Use GitHub private vulnerability reporting when it is enabled for the
repository. If it is unavailable, contact the repository owner privately
before opening a public issue. Include the affected provider, Hermes commit,
operating system, and a minimal reproduction with all tokens, account data,
paths, and private log content removed.

Do not submit live credentials, browser data, OAuth tokens, vendor credential
stores, or unrestricted command output.

## Security boundary

The plugins may launch only documented ACP-capable vendor CLIs. Implementations
that scrape browser state, read or replay credentials, call undocumented
consumer endpoints, spoof product identity, or bypass billing, quota,
subscription, or regional controls are outside the supported design.

Authentication remains entirely owned by each vendor CLI. In particular,
`grok-acp` launches only SpaceXAI's documented `grok agent stdio` transport;
users authenticate beforehand with the normal Grok Build browser flow or
`grok login --device-auth`. The repository checker validates declarations and
executable availability only: it does not launch an agent, inspect login state,
or read credential files.

Gemini Google-account login is supported only as state owned and used by the
official CLI launched in its documented ACP mode. Extracting or replaying its
OAuth data, or directly accessing the service behind Gemini CLI, is not part of
this project. Qwen's discontinued OAuth flow is not represented as current.
DeepSeek cloud and Inflection's developer API are not included because their
documented developer routes require API keys; supported open-weight models can
instead use Hermes' native local-model integrations.
