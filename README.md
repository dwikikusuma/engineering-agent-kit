

## Quick Start

From the kit root, run `make setup` to check the static repository configuration.
It requires Git, Python 3.11+, PyYAML, and markdown-it-py. Run `make test` for
the automated suite, `make verify` for read-only environment checks, and
`make help` for available commands.

For Ubuntu 24.04 server setup and migration, follow the
[server setup guide](docs/server-setup.md). Plan host provisioning separately,
use `make bootstrap-user` as the non-root account, and authenticate manually.
Fresh-server installation is awaiting verification.

## Optional Extensions

[Anti-slop](extensions/antislop/README.md) is the recommended frontend
extension. It provides UI, accessibility, and responsive quality checks
alongside the project's approved `DESIGN.md`. Run `make antislop-install`
if you want the default profile, then restart your Codex or T3 Code session.
The frontend agent can work with the kit's internal standards on its own.
