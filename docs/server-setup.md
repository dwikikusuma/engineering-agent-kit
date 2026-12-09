# Server setup

The supported host is Ubuntu 24.04 LTS on x86-64 or ARM64 with a local Bash
account. Systemd resource controls require a running system manager and cgroup v2.
The kit separates administrator provisioning, per-user runtime setup, manual
sign-in, static validation, and runtime checks. A complete installation on a
disposable fresh server is **NOT_RUN**. Treat installation and rollback as
unverified until that run succeeds.

## Fresh server

### 1. Retrieve and inspect the kit

Start with a working administrator login, a trusted Ubuntu package configuration,
Python 3, Git, and working outbound HTTPS. Use the Ubuntu image's package manager
to install Python 3 or Git if the image lacks them. Use a trusted, administrator-owned
checkout outside any agent-writable directory. Obtain the repository URL and full
commit SHA from your approved source and set `kit_url` and `kit_revision` in the
administrator shell before running these commands.

```sh
git clone -- "$kit_url" engineering-agent-kit
cd engineering-agent-kit
git checkout --detach "$kit_revision"
test "$(git rev-parse HEAD)" = "$kit_revision"
git status --short
git show --stat --oneline HEAD
git ls-tree -r --name-only HEAD
```

Check the approval or signature for the revision through the channel that supplied
it. Read [AGENTS.md](../AGENTS.md), the [host entry point](../scripts/setup/bootstrap-host.sh),
its [implementation](../scripts/setup/bootstrap_host.py), the [shared checks](../scripts/setup/common.py)
and the [version pins](../config/versions.env) before invoking the host script. Never
run it as root from a checkout the agent account can modify.

### 2. Plan and apply host setup

Copy [the example](../config/bootstrap.env.example) to a root-owned regular file
in an administrator-controlled directory outside the checkout. Apply requires
a root-controlled path and rejects symbolic links to the configuration file,
files over 16 KiB, and paths writable by other users.
Set `AGENT_USER` to the intended local account and `WORKSPACE` to a relative path
below its home. Put one unquoted `KEY=value` on each line. Whole-line comments and
blank lines are accepted. Choose the four optional limits together using
[the examples below](#shared-and-dedicated-vps). Set `host_config` to the absolute
path of this file.

```sh
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
  ./scripts/setup/bootstrap-host.sh --config "$host_config" --create-user --dry-run
```

Review the account, paths, current modes, prerequisites, and proposed resource
ceilings. Default execution also plans. For a pre-existing account you can omit
`--create-user`. An administrator who approves the plan runs the following from a
root login shell. Reuse the same checkout and configuration.

```sh
env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
  ./scripts/setup/bootstrap-host.sh --config "$host_config" --create-user --apply
```

Apply installs missing Ubuntu packages, creates the account when requested, and
makes the target home and workspace private. It preserves existing ownership and
files and changes directory modes only at the two target directories. A new
account has a locked password and needs administrator-approved access. Set up
the account's server login manually using your existing access policy. The script
makes no grants to the account.

### 3. Sign in as the agent account and bootstrap

Clone the same pinned revision into the configured workspace as the agent user.
If the kit is private, complete the GitHub SSH setup below before cloning. Set
`kit_url` and `kit_revision` for this shell as well. The commands assume
`WORKSPACE=workspace`. Use your configured relative path if it differs.

```sh
cd "$HOME/workspace"
git clone -- "$kit_url" engineering-agent-kit
cd engineering-agent-kit
git checkout --detach "$kit_revision"
test "$(git rev-parse HEAD)" = "$kit_revision"
./scripts/setup/bootstrap-user.sh --dry-run
make bootstrap-user
```

For a custom workspace, pass a readable copy of the non-secret bootstrap
configuration to both user commands. The explicit apply command is
`./scripts/setup/bootstrap-user.sh --config "$user_config"`. The bootstrap
requires the correct non-root Bash account and private home. It reuses exact
runtime matches on PATH after checking executable ownership and all path
components. Reuse assumes that you trust the other executables in those
runtime directories. It installs absent runtimes under
`~/.local/share/engineering-agent-kit`, and stops on conflicts. The managed PATH
and umask block runs before Ubuntu's non-interactive `.bashrc` guard and after
the usual login profile PATH updates. Custom startup code can skip the block
or override its settings.
Always check a new connection from the SSH client.

```sh
ssh agent-host 'node --version && npm --version && codex --version'
ssh agent-host 'sh -lc "node --version && npm --version && codex --version"'
```

Here and below, `agent-host` is a local SSH alias for the non-root account. Confirm
the VPS SSH host key through the provider console or the administrator before
accepting it. A mismatch needs investigation before reconnecting.

### 4. Authenticate manually

- **GitHub SSH.** Enroll a new key for this account and host with the appropriate
  GitHub user or repository, and confirm the server's GitHub SSH host key.
  Run `ssh -T git@github.com` manually and check that the greeting identifies
  the intended account. GitHub returns exit 1 for a successful greeting because
  it provides no shell. [GitHub SSH setup and testing](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection)
- **Codex.** Run `codex login` or `codex login --device-auth` on the new server and
  complete the sign-in personally. Inspect the supported status command with
  `codex login status --help` before using it. The verifier leaves authentication
  unverified because the CLI's status implementation can load its credential
  stores and its output varies by auth method. [Codex authentication](https://learn.chatgpt.com/docs/auth)

### 5. Configure trust, sandbox and T3 Code

Open the reviewed checkout in Codex and grant project trust only after inspecting
its configuration and specialist instructions. You can start the CLI for an
interactive smoke test with the following settings.

```sh
codex --sandbox workspace-write --ask-for-approval on-request
```

Check active permissions and writable roots in the running session. Keep
credentials and other projects outside the agent work area. Review network
access, approval behavior, and MCP or connector grants separately from shell
sandbox settings. T3 Code may apply a different effective session policy.
For the connector-free engineering baseline, effective policy checks and
synthetic credential regression, see [Adopt the engineering runtime](runtime-security.md).
[Codex project configuration](https://learn.chatgpt.com/docs/config-file/config-basic)
and [permissions](https://learn.chatgpt.com/docs/permissions)

For desktop-managed SSH, go to **Settings → Environments → Add environment → SSH**
and enter the verified SSH alias. T3 Code installs or reuses its remote runtime
and manages the SSH tunnel. Select the cloned checkout on that environment. Use
the `sh -lc` SSH check above for provider discovery and inspect the new
session's permissions after connecting. Use the T3 desktop settings to opt in
to this step. [T3 Code remote access](https://github.com/pingdotgg/t3code/blob/main/docs/user/remote-access.md#desktop-managed-ssh)

### 6. Verify and smoke test

```sh
make setup
make test
make verify
```

For configured ceilings or a non-default workspace, use
`./scripts/setup/verify-environment.sh --config "$user_config"`. The verifier
reports `PASS`, `FAIL`, `WARN`, `NOT_APPLICABLE`, and `UNVERIFIED`. A `FAIL`
returns a nonzero exit code. The cgroup checks observe the verifier process
and its visible ancestors. With configured limits, they compare the target
user slice separately from the current process's inherited limits. The clean
non-interactive shell test exercises
the generated PATH block without sourcing the rest of the user's startup
files. Actual SSH connections, authentication, and Codex/T3 permissions
require their own evidence.

In a trusted Codex or T3 session, ask the Lead to dispatch the registered
`explorer` for a read-only summary of the kit README, then wait for the
child to return. Use only the reviewed kit for the smoke test. Capture the
ability to select the named profile, the child ID, actual execution and
model telemetry when exposed, and effective child identity, workspace,
permissions, approval policy, network and tool grants. Compare these to
the [orchestration standard](../standards/agent-orchestration.md#effective-runtime-permission-preflight).
Keep ORCH-07 **BLOCKED** until actual child execution telemetry is available.
Local configuration, a child's prose, and version output by themselves leave
the effective runtime checks unverified.

## Shared and dedicated VPS

Use an ordinary account with a private home and workspace. Administrator and
other privileged accounts are outside ordinary user isolation guarantees.
Check group memberships and separately managed grants. Per-user CPU and memory
ceilings help protect other users on a shared host. They do not reserve capacity
or limit disk, network, or traffic to external services. Monitor disk and
shared resource contention and allow headroom for the host and other users.

This shared-host example assumes at least two online CPUs, at least 4 GiB of
host RAM, and no swap allowance for the agent.

```ini
AGENT_USER=kit-agent
WORKSPACE=workspace
CPU_QUOTA=125%
MEMORY_HIGH=2G
MEMORY_MAX=3G
SWAP_MAX=0
```

This dedicated-host example assumes at least four online CPUs, a 12 GiB or
larger host, and at least 1 GiB of configured swap. Allocate less than the
host total so system services have room.

```ini
AGENT_USER=kit-agent
WORKSPACE=projects
CPU_QUOTA=350%
MEMORY_HIGH=8G
MEMORY_MAX=10G
SWAP_MAX=1G
```

A CPU quota of 100% is one logical CPU. Memory values use bytes or binary
`K`, `M`, and `G` suffixes. `MEMORY_HIGH` triggers reclaim pressure,
`MEMORY_MAX` is a ceiling, and `SWAP_MAX=0` disables swap usage for that
slice. Omit all four values to leave host resource configuration alone.
If existing unit files already set resource controls, the plan stops and
asks for administrator review. It also stops if a foreign drop-in with
the same basename would mask or be masked by the kit file. Ancestor and
container limits can be more restrictive than the host figures. Confirm
with a new process in the user slice after applying. [systemd resource controls](https://freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)

## Migrate an existing server

1. Record the approved Git revisions and remotes for the kit and each project.
   Git preserves tracked instructions, settings, templates, files and history.
   Inventory unpublished changes, ignored work products, user settings, and
   local artifacts separately. Transfer only approved files using a suitable
   backup or export and check permissions and integrity after transfer.
2. Verify the new server's SSH identity through a trusted channel. Enroll
   access for the new account and recreate GitHub and Codex authentication
   manually. Keep private SSH keys, agent sockets, token files, Codex stores,
   old host keys, and authenticated session state out of automatic transfers.
3. Plan with the new host's resources, bootstrap the target account, and
   restore project checkouts and approved working artifacts. Review local
   overrides before recreating them. Verify actual sessions on the new host
   before switching daily work. Retain the old server and backups during
   the cutover if possible.
4. Reinstall any required [Anti-slop profile](../extensions/antislop/README.md)
   explicitly from the pinned manifest. T3 and other integrations are separate
   opt-in setup steps.

## Recovery and upgrades

- **Host.** Record original directory modes and back up permissions and ACLs
  before apply. Restore those settings only on the target directories if
  necessary. If the kit created a new account, disable or remove it using your
  normal access-management process after preserving workspace data. The kit
  avoids automated account and package removal. Check APT history before
  rolling back newly installed packages so other users retain dependencies.
- **Systemd.** Back up existing administrator settings. The only kit drop-in
  is `/etc/systemd/system/user-UID.slice.d/60-engineering-agent-kit.conf`.
  To recover or change a previous kit plan, confirm the numeric UID and the
  managed file contents, back up that file, and remove it or restore a prior
  known-good copy. Run `systemctl daemon-reload` in an administrator session.
  If the first apply wrote the file and reload failed, inspect the error.
  Reapplying the same plan keeps the file and retries the reload. Check a
  fresh session and the effective cgroup. Plan
  replacement activity when the agent is idle, especially before lowering
  memory limits. Preserve other systemd files.
- **User.** Back up shell startup files before apply. To roll back, remove
  only the delimited kit block from each file the plan listed, or restore
  your saved copies if safe. Switch away from the managed runtime before
  removing its version directories. Keep any user authentication and
  workspace data. An interrupted setup can be rerun after resolving the
  cause. Completed archives are reused and an unchanged startup block is
  left in place.
- **Pins.** [The version file](../config/versions.env) pins Node.js 26.14.0,
  its bundled npm 11.21.3, and Codex CLI 0.174.0. The existing Ubuntu x86-64
  installation reports all three versions. Node hashes come from the
  release's SHA-256 manifest. Codex uses the complete upstream Linux release
  package, including its adjacent runtime helpers, with the GitHub release
  asset digest. The npm wrapper for the same Codex release declares Node
  16 or newer. The bootstrap performs SHA-256 verification before extracting
  each archive and checks installed versions before activation.
  [Node release](https://nodejs.org/dist/v26.14.0/SHASUMS256.txt),
  [Codex release](https://github.com/openai/codex/releases/tag/rust-v0.174.0),
  [Codex npm metadata](https://registry.npmjs.org/@openai%2fcodex/0.174.0)
- **Compatibility changes.** Review upstream release notes, available
  architectures, official digests and artifact layout before updating
  `config/versions.env`. Run validation and tests, then test the new pins,
  SSH resolution, authentication and specialist execution on a disposable
  supported host. On an existing server remove the old managed PATH block
  only after backing it up, and resolve any conflicting runtime on PATH
  before reapplying. Keep old version directories for rollback until the new
  version is verified.

Static validation requires Python 3.11+, PyYAML (`python3-yaml`), and
markdown-it-py (`python3-markdown-it`). Ubuntu provides these packages.
The validator uses Git to distinguish internal skills from optional local
extensions, checks CommonMark links and Markdown heading fragments, and
validates the extension manifest without loading third-party skill instructions.
Static integrity covers repository declarations. It leaves effective runtime
discovery, permissions and model execution for live verification.
