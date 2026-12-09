# Adopt the engineering runtime

Use this guide for trusted Engineering Agent Kit projects on Linux.
Keep credentials and other projects outside the agent work area. Treat the
human SSH shell, the T3/Codex services, the agent shell and native children,
and app and management tools as separate boundaries. For host provisioning
and authentication, see the [server setup guide](server-setup.md).

## Trust and connector-free configuration

1. Review the pinned checkout, `AGENTS.md`, `.codex/`, and the project skills.
   Merge the [engineering configuration](../config/codex-engineering.toml.example)
   into the project's `.codex/config.toml`. Retain existing settings and TOML
   tables. The relevant delegation settings are `agents.enabled = true` and
   `agents.max_threads = 2`. Set `features.apps = false` for the engineering
   project. This leaves the human's connected accounts in place.
2. Grant trust in the provider that will open this checkout. If T3 uses its own
   provider configuration or Codex home, confirm trust and project-config origin
   there. Use an active session with the workspace sandbox and approval
   policy in effect for the task. In T3, use Supervised for read-only review
   and Auto-accept edits for authorized scoped writers.
3. Confirm the session loads the project configuration and keeps app
   connectors disabled with the registered native roles available. Check
   separately configured tool grants when the planned work depends on their
   restriction. Tool inventory shows model visibility. Runtime policy
   enforces the boundary.

Use the [optional standalone example](../config/codex-standalone.toml.example)
only with the installed Codex version and approved runtime. It supplies
read-only and workspace writer defaults, shell environment filtering, and
common local credential-directory denies. Check that the runtime can resolve
both profiles and enforce any credential paths and aliases applicable to the
actual deployment. T3 can pass its own sandbox policy per turn. A standalone
CLI result earns evidence for that route only. [Codex project configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Permission profiles](https://learn.chatgpt.com/docs/permissions)

## Local validation

From the kit checkout, run `make validate` for repository integrity and
`make test` for automated tests. Use the kit's validator to check the
application's adopted configuration.

```sh
make validate-adoption APPLICATION_ROOT=/path/to/application
```

The adoption command reads the project's `AGENTS.md`, `.codex/config.toml`,
registered profiles, required skills and standards, and model allocation
table. It works with files on disk before Git initialization or the first
commit and before an application README or kit bootstrap files exist. It
checks required kit references. The full kit link, template, manifest, and
pin checks belong to `make validate`.

`make verify` inspects the current local setup read-only. Use active session
settings and existing evidence for the controls an engineering task relies
on. Use the advanced procedures below when a concrete workload or deployment
risk calls for them. [Runtime controls](../standards/agent-orchestration.md#effective-runtime-permission-preflight)

## Stage a managed policy change

This procedure is for the human administrator after scoped independent review
and approval of the exact change, affected host and instances, maintenance
window, rollback and intended final state. Restore the prior state after a
temporary exercise unless the approval specifically authorizes persistence.
A managed read denial can constrain every applicable Codex session on the
host, including Full Access. Account for each instance that can load the
policy. Drain affected work before activation and keep ordinary work out until
reload and final-state verification are complete. Use the installed
runtime's documented managed policy location and precedence. [Managed deny-read requirements](https://learn.chatgpt.com/docs/enterprise/managed-configuration#enforce-deny-read-requirements)

1. Verify the live directory, file and ancestors are trusted and the managed
   policy location is protected from ordinary users. Stop for symlinks,
   unexpected ownership, file types or permissions. In administrator-only
   storage, record prior absence or capture an exact backup with ownership,
   modes and applicable ACLs, labels and extended attributes. Record a digest
   and the service instances that consume the policy.
2. Stage the candidate on the same filesystem in administrator-only
   storage. Merge the [managed example](../config/codex-requirements.toml.example)
   using the approved absolute path. Append it to the existing array and
   preserve the rest of the policy. Check that both documents parse and the
   only semantic change is the intended path. Verify the candidate's
   metadata and digest.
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
   specialist startup in fresh sessions, then verify the intended denial under
   the approved policy change scope.
5. On startup, compatibility or verification failure, hold the rollout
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

## Investigate a tool or transport boundary

Start with provider-supported configuration and existing redacted evidence.
When a specific action depends on a disputed boundary, use the smallest
authorized check that can resolve it. For an enforcement test, use an approved
inert fixture and a matched permitted control. Distinguish model inventory,
client approval rejection and server-side dispatch in the results. Keep the
affected action on hold while the required control is unverified.

## Runtime tooling

| Tool or record | Purpose |
| --- | --- |
| [Environment verifier](../scripts/setup/verify-environment.sh) and the three configuration examples above | Reusable read-only setup checks and configuration inputs. Verify effective permissions in the actual runtime. |
| [Synthetic credential fixture](../scripts/setup/credential-regression.py) | Optional Linux diagnostic for a separately authorized credential-boundary investigation. Routine unit tests exercise the fixture code with a mocked process boundary. |
