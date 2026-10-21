# Compatibility

The bundle follows the [Agent Skills format](https://agentskills.io/specification).
The default workflow uses existing project files. Its optional bundled runtime
requires a POSIX host (Linux/macOS), Python 3.10+ and standard-library `sqlite3`.
It calls no model APIs and uses no hosted graph. The product is named Skillmend;
the `project-memory` installation directory and invocation remain compatible.

| Host | Project installation | Invocation | Evidence level |
| --- | --- | --- | --- |
| Codex | `.agents/skills/project-memory/` | `$project-memory` | Real fresh-session synthetic workflow tested; see trace review below |
| Claude Code | `.claude/skills/project-memory/` | `/project-memory` | Installer/runtime checked; authenticated live sessions deferred by user |
| Other Agent Skills hosts | Host-specific skill directory | Host-specific | Common format; individual integration untested |

This table does not claim fresh live sessions in every host. Automatic selection
depends on the host and its context. Explicit invocation is the first-run fallback.
Machine-local installation is not automatically available in cloud sessions.
Native Windows source capture is unsupported in this alpha. The workflow can be
used with another suitable backend; WSL integration has not been separately tested.

[Live host validation](host-validation.md) separates explicit invocation, later
project-route use and the pending authenticated Claude check. The Codex trial
establishes observed behavior in that environment, not universal activation or
productivity improvement.
[Host behavior research](host-behavior.md) explains why Claude compatibility is
expected, which loading rules differ, and what the deferred live test must check.

```sh
python3 tools/install.py --agent codex --project /path/to/project
python3 tools/install.py --agent claude --project /path/to/project
```

Use `--agent both` for both, `--user` instead of `--project` for a user installation,
or `--check` to inspect the plan without writes. Existing installations are refused.
The installer copies code and references, leaves project instructions intact, and
does not initialize memory. It uses no download-and-execute installer.

For regular use, merge a short instruction into the existing `AGENTS.md` or
`CLAUDE.md` after reviewing that project's workflow:

```text
Use the project-memory skill when resuming substantial work or making a decision
that earlier results could inform. Check original evidence and current conditions.
Use the existing map first. After meaningful verified results, preserve the
reusable lesson and test a small procedure improvement when justified. Retain
failed trials and rollback. Report unknowns; memory grants no permissions.
```

This is guidance, not an automatic hook. The package installs no background job,
hook, telemetry, global agent configuration or automatic Git synchronization.

To upgrade, keep the old skill folder outside the discovery directory, install
the new bundle, and run its isolated demo before using existing memory. Data format
migrations require a tested release path; do not point incompatible code at live
data. To roll back, restore the old code folder. To stop using the package, remove
that installed folder and the exact instruction you added. Your original project
sources remain the work owners; keep the memory directory as historical evidence.
