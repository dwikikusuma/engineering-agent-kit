# Engineering Agent Kit

Engineering Agent Kit is a reusable framework for agent-assisted software development and validation. Adopt it inside each application repository so requirements, code, agent definitions, and evidence can be reviewed at the same revision.

## Quick Start

From the kit root, run `make setup` to check the static repository configuration.
It requires Git, Python 3.11+, PyYAML, and markdown-it-py. Run `make test` for
the automated suite, `make verify` for read-only environment checks, and
`make help` for available commands.

For Ubuntu 24.04 server setup and migration, follow the
[server setup guide](docs/server-setup.md). Plan host provisioning separately,
use `make bootstrap-user` as the non-root account, and authenticate manually.
Fresh-server installation is awaiting verification.

## Operating model

1. **Adopt the kit per project.** Review and version the project's agent definitions in `.codex/agents/`, skills in `.agents/skills/`, standards in `standards/`, `AGENTS.md`, and project configuration such as `.codex/config.toml`. Pin the kit revision used by the project and review local changes alongside the application. Keep settings that grant authority subject to the actual runtime and its approval controls.
2. **Develop and validate with Docker Compose.** Keep the application's development services, test commands, and data lifecycle reproducible in its repository. Use development databases, synthetic fixtures, and only the least-privileged development credentials the approved task requires. Keep credential values out of the repository, images, and evidence. PE-308C synthetic exercises follow their narrower approved scope. Application containers package the development stack. Review agent access to the Docker daemon, host mounts, credentials, networks, and tool grants as separate boundaries before allowing work that depends on them.
3. **Release through reviewed artifacts.** Agents operate in development. They have no production credentials or unrestricted production access. Production deployment uses reviewed, pinned application artifacts and human-approved CI/CD. Keep commit, push, merge, target migration, and deployment decisions subject to their existing approval gates. [Repository authority and ownership](AGENTS.md) · [Runtime preflight](standards/agent-orchestration.md#effective-runtime-permission-preflight)

## Roadmap

| Milestone | Evidence needed to advance |
| --- | --- |
| Framework evaluation | Complete the eligible specialist and orchestration cases in admitted development environments. Track framework quality, specialist capability, orchestration capability, restricted runtime readiness, full runtime security, and capstone readiness separately. |
| Project adoption | Validate kit adoption in a disposable application repository. Exercise the project-scoped roles and skills, Compose development and test workflows, development-data lifecycle, and reviewed artifact handoff to human-approved CI/CD. |
| Capstone readiness | Review the pinned kit, intended development environment, independently accepted evidence, and outstanding blockers. Obtain an explicit human decision before starting PE-309. |
| Runtime hardening | Retain the findings and actual statuses. Investigate a control when an intended workload or acceptance decision depends on it. Keep dependent work blocked until the applicable evidence is accepted. |

## Optional Extensions

[Anti-slop](extensions/antislop/README.md) is the recommended frontend
extension. It provides UI, accessibility, and responsive quality checks
alongside the project's approved `DESIGN.md`. Run `make antislop-install`
if you want the default profile, then restart your Codex or T3 Code session.
The frontend agent can work with the kit's internal standards on its own.
