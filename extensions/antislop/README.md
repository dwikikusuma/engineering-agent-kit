# Anti-slop

Anti-slop is the kit's recommended optional frontend extension. It filters
generic UI patterns, checks accessibility and responsive behavior, and defines
an evidence-based Delivery Gate. An approved project `DESIGN.md` supplies the
visual direction, including identity, typography, palette, and layout
preferences. Project requirements, engineering standards, security constraints,
and approval gates take precedence.

## Install and activate

Use Linux, macOS, or WSL with a POSIX filesystem, Python 3.11 or newer, Git,
and Make. Install and update require HTTPS access to the public upstream
repository. Status and removal work offline with Python alone through the
installer script.

From the kit root, run the commands you need.

```sh
make setup
make antislop-install
make antislop-install PROFILE=extended
make antislop-status
make antislop-update
make antislop-remove
```

| Profile | Skills |
| --- | --- |
| `default` | `antislop`, `antislop-ui`, `antislop-human`, `antislop-layoutmobile` |
| `extended` | All default skills plus `antislop-copywriting` and `antislop-code` |

Use either install command to select or switch the profile. For a separate
Git project, run `python3 /path/to/engineering-agent-kit/scripts/extensions/antislop.py install`
from that project. Add `--profile extended` for the extended profile. The same
script exposes `status`, `update`, and `remove`. The installer uses the
nearest enclosing Git project or kit root as the destination.

Restart the Codex or T3 Code session after installing, updating, or removing
skills so the runtime refreshes skill discovery. Installation is optional.
For applicable UI implementation, the frontend agent verifies the local
installation and defaults to **during** mode when verification succeeds.
Provide the approved design direction and expect the upstream Delivery Gate
alongside the kit's normal validation. The agent skips Anti-slop for
unrelated work or when the task explicitly asks to skip it. It reports
absence or an integrity blocker and continues with internal standards.
Activation uses the assignment and kit policy without reading or writing
user-level preferences. See the
[Frontend Implementation skill](../../.agents/skills/frontend-implementation/SKILL.md).

## Pin and manage

The [manifest](manifest.toml) pins version 4.1.0 to
`aff9f88931fd0b168d4d350e6a94c17cd9682c7e`. To approve an update, review the
exact upstream commit, version metadata, licenses, skill contents, and file
dependencies. Record the approved commit and version in the manifest and
adjust the required files if needed. Then run `make antislop-update`. Update
retains the current profile and fetches the approved pin.

The project-local install includes the complete selected directories under
`.agents/skills/`, the standalone `.agents/antislop.md` alongside `skills/`,
and `.agents/antislop.LICENSE`. The receipt records the release, profile,
and SHA-256 hashes. The offline status script returns 0 for an intact install
matching the pin, 3 when absent, and 1 for an error, a mismatch, or an integrity
conflict. The Make target treats absence as a successful status check.
If files are changed, missing, or added inside a managed directory,
inspect the reported paths and restore the approved contents or move the
affected installation and receipt aside manually before retrying. The installer
preserves unmanaged, modified, and incomplete installations for human review.

## Upstream and limitations

Anti-slop is by Miqdad Badjuber and is MIT-licensed. The UI and accessibility
skills also bundle Addy Osmani's MIT notices for adapted Web Quality Skills
material. The installer preserves these notices verbatim. See the
[upstream release tree](https://github.com/miqdadbadjuber/anti-slop/tree/aff9f88931fd0b168d4d350e6a94c17cd9682c7e)
and [root license](https://github.com/miqdadbadjuber/anti-slop/blob/aff9f88931fd0b168d4d350e6a94c17cd9682c7e/LICENSE).

The initial profiles exclude `antislop-pixel`, which requires separate browser
and dependency validation. The accessibility folder includes its upstream
helpers as files. The installer executes no upstream code, registers no MCP
servers, and changes no user settings. The agent uses the installed text checks
and project-approved tooling for evidence.

Use a writable project on one filesystem and avoid editing the managed paths
during an installer operation. A process kill or system interruption during
publication can leave `.agents/antislop-work/` with backups. Inspect the
receipt and backups before moving that directory or retrying. The local receipt
detects accidental drift and relies on a trusted project filesystem.
