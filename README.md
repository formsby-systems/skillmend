# Project Memory Graph

**Give your coding agent a project memory it can check.**

A portable skill for Codex, Claude Code and other Agent Skills hosts. Preserve
what failed, what worked, why it mattered, and when it applies—then recover the
relevant evidence in the next session.

Local SQLite. Python standard library. No API keys, graph server or telemetry.
**Alpha:** useful memory mechanics are testable; productivity gains are not yet
established.

## The problem

A new session remembers the map but misses the failed experiment. An old passing
test is reused after the code changes. A good fix stays buried in chat.

Project Memory Graph connects observations, lessons and procedures to captured
source evidence. It keeps corrections and history, flags changed sources, and
returns a small task packet. Your project's original requirements, workboard and
result owners keep their authority.

```mermaid
flowchart LR
    G[Project goal] --> O[Observed result]
    O --> L[Evidence-backed lesson]
    L --> P[Procedure or regression check]
    P --> U[Later task and observed outcome]
    U --> L
```

The skill teaches the learning workflow. The bundled runtime makes records,
relationships and source captures persistent. This is external memory, not model
training or a promise that an agent can never repeat a mistake.

## Try it

Requires Linux/macOS and Python 3.10+ with `sqlite3`. The demo uses an isolated temporary project:
it observes a numeric sorting failure, records a lesson, corrects the behavior,
consults the lesson before another task, and captures the later result.

```sh
git clone https://github.com/formsby-systems/project-memory-graph.git
cd project-memory-graph
python3 tools/demo.py
```

## Give it to your agent

Install the self-contained skill into your project:

```sh
# Choose your agent, or use --agent both.
python3 tools/install.py --agent codex --project /path/to/your/project
python3 tools/install.py --agent claude --project /path/to/your/project
```

Then invoke `$project-memory` in Codex or `/project-memory` in Claude Code:

```text
Use the project-memory skill to inspect this project's goal, current evidence and
existing memory workflow. Set up the smallest useful project knowledge graph if
one is needed. Preserve our current work owners. Show what is known, what failed,
which lessons apply now, and what remains unknown. Verify recovery before relying
on it. Capture only selected nonsecret evidence.
```

The installer refuses overwrites and leaves existing instructions intact. For
ongoing use, review and merge the short routing instruction in
[compatibility and rollback](docs/compatibility.md). Other compatible hosts can
load `skills/project-memory/`; local Python execution is still required.

## What you get

- Typed records and explicit relationships, backed by original source captures.
- Project identity checks, bounded retrieval and visible source freshness.
- Conflicts, append-only corrections and historical views.
- Atomic updates, replay receipts and consistent backup/isolated restoration.
- A learning workflow that connects earlier evidence to a later observed result.

Read [the runtime guide](skills/project-memory/references/runtime.md) for commands
and examples, [architecture](docs/architecture.md) for semantics and limits, and
[research](docs/research.md) for the evidence behind the design.
See [validation](docs/validation.md) for what was actually checked and what remains
unproved.

## Keep expectations precise

This is a small local evidence graph with lexical retrieval. It does not implement
OWL, general logical inference, embeddings, automatic transcript extraction or
a distributed multi-agent scheduler. Native memory or one checkpoint file can
be enough for a small task. Use a richer backend when your actual workload needs
it; the skill can work with an existing compatible service.

The runtime is local, but recalled content enters your agent's context and follows
that host/provider's data handling. Source captures and backups may contain
sensitive material. Keep them private; do not commit or upload them automatically.
See [data handling](docs/privacy.md).

## Help make it useful

Run `python3 -m unittest discover -s tests -v` and try the demo. Share small sanitized
reproductions, onboarding problems and measured results—including failures. See
[contributing](CONTRIBUTING.md) and [evaluation](docs/evaluation.md). If the workflow
helps your project, a star helps other people find it.

MIT licensed. Research papers and linked third-party projects retain their own
licenses; no paper text, private project memory or third-party implementation is
bundled.
