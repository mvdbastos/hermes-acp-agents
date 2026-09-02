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
