# Engineering Agent Kit

Engineering Agent Kit is a reusable software engineering framework for trusted personal development on local machines and personal VPS environments. Adopt it inside each application repository so requirements, code, agent definitions, and evidence can be reviewed at the same revision.

## Quick Start

From the kit root, run `make setup` to check the static repository configuration.
It requires Git, Python 3.11+, PyYAML, and markdown-it-py. Run `make test` for
the automated suite, `make verify` for read-only environment checks, and
`make help` for available commands.

For Ubuntu 24.04 server setup and migration, follow the
[server setup guide](docs/server-setup.md). Plan host provisioning separately,
use `make bootstrap-user` as the non-root account, and authenticate manually.

## Operating model

1. **Adopt the kit per project.** Review and version the project's agent definitions in `.codex/agents/`, skills in `.agents/skills/`, standards in `standards/`, `AGENTS.md`, and project configuration such as `.codex/config.toml`. Record the kit revision and review local changes alongside the application.
2. **Approve the development scope once.** Agree on the requirements, authorized tools, workspace and delegated design choices up front. Use the approval for design, implementation, independent review, validation and bounded corrections within that scope. Preserve the effective workspace sandbox, approval policy and host isolation. [Project approval](standards/agent-orchestration.md#project-approval)
3. **Keep development reproducible.** Use local tests and representative synthetic fixtures. For applications with services, keep development and test commands and the data lifecycle in the repository. If using Docker Compose, account for Docker daemon access, host mounts, credentials and networks where the work depends on those boundaries.
4. **Release through reviewed artifacts.** Keep production credentials and unrestricted production access out of development. Use reviewed, revision-matched artifacts and human-approved CI/CD. Commits, pushes, merges, target migrations and deployments require separate authorization. [Repository authority and ownership](AGENTS.md)

## Roadmap

| Milestone | Status and next step |
| --- | --- |
| P0 | Done. |
| P1 | Done. |
| P2 | Existing registered native dispatch and scoped sandbox observations support proceeding to pilot approval under the current policy. Use the actual controls for the pilot session and resolve any risk affecting a planned action. |
| P3 | Run the [existing bounded checkout CLI pilot](examples/orchestration-workflows.md#synthetic-checkout-cli-pilot) after one project approval in the prepared project with its workspace sandbox and connector restrictions in effect. |
| P4 | Evaluate remaining specialist capabilities through practical engineering cases. |
| P5 | Review practical engineering readiness and relevant outstanding limitations. |
| P6 | Build the capstone after project approval. |

## Optional Extensions

[Anti-slop](extensions/antislop/README.md) is the recommended frontend
extension. It provides UI, accessibility, and responsive quality checks
alongside the project's approved `DESIGN.md`. Run `make antislop-install`
if you want the default profile, then restart your Codex or T3 Code session.
The frontend agent can work with the kit's internal standards on its own.
