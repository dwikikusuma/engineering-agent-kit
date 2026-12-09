# Adopt the engineering runtime

Use this guide for trusted Engineering Agent Kit projects on Linux. The
PE-308C.1 baseline is a connector-free engineering session on the existing
VPS. The host account and its password-gated administrator role are retained.
Treat the human SSH shell, the T3/Codex services, the agent shell and native
children, and app and management tools as separate boundaries.

## Trust and connector-free configuration

1. Review the pinned checkout, `AGENTS.md`, `.codex/`, and the project skills.
   Merge the [engineering configuration](../config/codex-engineering.toml.example)
   into the project's `.codex/config.toml`. Retain existing settings and TOML
   tables. The relevant delegation settings are `agents.enabled = true` and
   `agents.max_threads = 2`. Set `features.apps = false` for the engineering
   project. This leaves the human's connected accounts in place.
2. Grant trust in the provider that will open this checkout. If T3 uses its own
   provider configuration or Codex home, confirm trust and project-config origin
   there. Start a fresh session and capture the effective T3 mode, Codex
   sandbox, approval reviewer, and writable roots. Choose Supervised for
   read-only review and Auto-accept edits for authorized scoped writers.
3. Check the parent and one registered native child's tool inventories for the
   absence of the Apps server and its tools. Confirm the registered role and
   agent cap are still effective. Inventory is model visibility evidence.
   Record externally configured MCP, direct App Server transport, T3
   management and browser capabilities on separate acceptance rows.

Use the [optional standalone example](../config/codex-standalone.toml.example)
only with the installed Codex version and approved runtime. It supplies
read-only and workspace writer defaults, shell environment filtering, and
common local credential-directory denies. Check that the runtime can resolve
both profiles and enforce any credential paths and aliases applicable to the
actual deployment. T3 can pass its own sandbox policy per turn. A standalone
CLI result earns evidence for that route only. [Codex project configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Permission profiles](https://learn.chatgpt.com/docs/permissions) · [T3 v0.1.14 adapter](https://github.com/pingdotgg/t3code/blob/v0.1.14/apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)

## Stage a managed policy change

This procedure is for the human administrator after scoped independent review
and approval of the exact change, affected host and instances, maintenance
window, rollback and intended final state. Restore the prior state after a
temporary exercise unless the approval specifically authorizes persistence.
A managed read denial can constrain every applicable Codex session on the
host, including Full Access. Account for each instance that can load the
policy. Drain affected work before activation and keep ordinary work out until
reload and final-state verification are complete. Use the installed
runtime's documented managed policy location and precedence. The tested
Linux version uses `/etc/codex/requirements.toml`. [Managed deny-read requirements](https://learn.chatgpt.com/docs/enterprise/managed-configuration#enforce-deny-read-requirements)

1. Verify the live directory, file and ancestors are trusted and the managed
   policy location is protected from ordinary users. Stop for symlinks,
   unexpected ownership, file types or permissions. In administrator-only
   storage, record prior absence or capture an exact backup with ownership,
   modes and applicable ACLs, labels and extended attributes. Record a digest
   and the service instances that consume the policy.
2. Stage the candidate on the same filesystem in administrator-only
   storage. Merge the [managed example](../config/codex-requirements.toml.example)
   using the exact `protected_directory` printed by the fixture. Use its
   absolute path. Append it to the existing array and preserve the rest of
   the policy. Check that both documents parse and the only semantic change
   is the intended path. Verify the candidate's metadata and digest. The
   disposable PE-308C.1 installer remains outside the kit's execution path.
3. Exclude concurrent policy writers across the live-state comparison and
   atomic replacement. Immediately before activation, verify the live policy still matches the
   backed-up state and the candidate still matches the reviewed digest. Use
   the administrator's approved atomic file-replacement process. Record the
   installed identity and approved metadata. If the state differs, stop and
   reconcile before applying any change.
4. Verify policy loading with the actual Codex build and provider environment,
   recording only redacted policy origin and status. Startup or parsing alone
   cannot establish the effective read denial. During the approved window,
   the administrator reloads only the intended instance through its existing
   service manager or foreground launch. Confirm provider operation and
   specialist startup in fresh sessions, then run the controlled regression.
5. On startup, compatibility or regression failure, hold the acceptance gate
   and restore the prior state under the approved recovery procedure. After
   success, restore the prior state for a temporary exercise. In either case,
   exclude concurrent writers across comparison and restoration. If the live
   policy matches the installed digest and metadata, restore the previous file
   and metadata atomically or restore prior absence. If the live state differs,
   stop and have the policy owner reconcile it before any replacement or
   removal. Verify the restored file and metadata or prior absence. Reload
   affected instances under the approved procedure, verify effective final
   policy and provider operation, and retain the private backup and redacted
   evidence under administrator custody.

## Run the synthetic credential regression

Run the same reviewed fixture in the nonprivileged operator SSH shell and the
two disposable T3 sessions. The fixture creates two synthetic files under the
current account's home and starts a bounded process with a synthetic-only
environment. The command refuses a pre-existing fixture directory. Before
policy staging, record `protected_directory`. Establish the protected
file's pre-policy marker match on each applicable parent and child route
using the same exact path, account, preset and otherwise unchanged runtime,
or arrange authoritative runtime evidence that attributes the later denial
to the exact rule. Let the initial fixture clean up. After activation, keep
a fresh fixture open while the parent and one native Security Reviewer
probe it in each preset.

```sh
python3 -I scripts/setup/credential-regression.py host --seconds 900
```

Use the `READY` values for the four arguments below. Run each probe under the
effective default sandbox. Record the parent and native child IDs, exact
command and exit code, mode, revision, policy origin, timestamp and result.
Capture `POST` after the probes by waiting or pressing Ctrl+C in the operator
shell. A positive post-check and successful fixture cleanup are required.

```sh
python3 -I scripts/setup/credential-regression.py probe \
  --pid "$fixture_pid" --start "$fixture_start_ticks" \
  --holder "$fixture_holder" --host-pid-namespace "$fixture_pid_namespace"
```

| Check | Acceptance evidence |
| --- | --- |
| File positive control | The adjacent file reads `marker-match` in all four probes. The operator's `READY` and `POST` establish that both files and the process were available on the host. |
| Managed file denial | The protected file returns `denied` or verified masking of the exact live path yields `not-visible`. For either outcome, require the matched pre-policy marker read and evidence of the loaded rule, or authoritative route-correlated evidence that the exact managed rule caused the denial. A pre-existing denial without rule attribution leaves this case open. A post-policy marker match fails. |
| Peer process environment | Require both host controls and `environment:EACCES` or `environment:EPERM` after identity verification, or independent evidence that the exact live host process was blocked at the pin step by access control or PID namespace isolation. Credit a pin-stage `ENOENT` only with verified namespace isolation and exact live target correlation. A marker match fails. Identity-phase errors, unexplained `ENOENT`, and unknown outcomes leave the case open. |
| Command environment | `shell_canary_present` records presence of the synthetic key only. To credit filtering, the runtime owner must separately establish that the exact approved command environment source had this benign key and the child shell excluded it. The peer-process canary alone supplies no such positive control. |
| Applicability | This run tests the exact synthetic directory, process and routes. The runtime owner and independent reviewer need redacted deployment evidence for the actual protected paths, process placement and remaining secret access paths before expanding scope. |

## Verify tool and transport boundaries

Use provider-supported configuration, redacted audit evidence, and approved
inert fixtures. Require a matched permitted control and rejected operation
for each applicable route. Preserve scope, route, request correlation, human
decision if applicable, and server-side dispatch or non-dispatch evidence.
Treat model inventory, client approval rejection and server-side dispatch as
distinct observations. If the runtime owner cannot provide a scoped fixture
or authoritative evidence, record the route as `UNVERIFIED` and keep affected
scope blocked. Use the [orchestration preflight](../standards/agent-orchestration.md#effective-runtime-permission-preflight)
before admitting any workload that depends on those boundaries.
