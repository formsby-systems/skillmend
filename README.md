# Project Memory Graph

**Turn project results into tested procedures your next agent can reuse.**

A project-specific learning workflow for Codex, Claude Code and other Agent Skills
hosts. Inspect what failed, preserve the evidence, test a better working procedure,
and put it on the route the next agent actually uses. A small evidence graph helps
recover earlier lessons and see which source files changed before reusing them.

Local SQLite. Python standard library. No graph server or telemetry. The memory
runtime needs no API key; your coding agent still needs its normal account access.
**Alpha:** useful memory mechanics are testable; productivity gains are not yet
established.

## The problem

Your agent remembers a passing test. The code or requirement has changed.
The old result is still useful history, but it cannot establish a current pass.

Project Memory Graph connects observations, lessons and procedures to captured
source evidence. It keeps corrections and history, flags changed sources, and
returns a small task packet. It can sit alongside an existing memory/workboard;
the bundled ledger is a small-project option. Concrete integrations with other
memory services are not included. Your project's original owners keep their authority.

```mermaid
flowchart LR
    G[Project goal] --> O[Observed result]
    O --> L[Evidence-backed lesson]
    L --> P[Procedure or regression check]
    P --> U[Later task and observed outcome]
    U --> L
```

The skill teaches the learning workflow. It can improve a project-owned skill,
check, reference or harness through a bounded trial: retain a baseline, declare
what would disprove the proposed improvement, test the normal entrypoint, and
keep or withdraw it with an exact rollback. Deployment, invocation and observed
benefit are tracked separately. Use your existing work and memory owners first.

The bundled runtime makes records,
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
Use the project-memory skill to inspect this project's goal, current work owners,
evidence, memory and agent procedures. Find one demonstrated recurring gap. Use
our existing systems where they fit. Propose and test the smallest project-owned
procedure, skill or harness change, with a baseline, falsifier and rollback.
Preserve failed trials and put an accepted change on the actual invocation route.
Distinguish installation, real use and observed benefit. Capture only selected
nonsecret evidence; verify recovery before relying on new memory.
```

The installer refuses overwrites and leaves existing instructions intact. For
ongoing use, review and merge the short routing instruction in
[compatibility and rollback](docs/compatibility.md). Other compatible hosts can
load `skills/project-memory/`; local Python execution is still required.

## Record a lesson without proposal JSON

After saving an actual result to its existing owner, record one sourced lesson:

```sh
python3 .agents/skills/project-memory/scripts/remember.py --root "$PWD" --key sorting1 --text "Use a numeric key for numeric score strings; check multi-digit inputs." --source docs/result.md
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" query --query "avoid the numeric sorting bug"
```

Initialize the project once through the skill first; `docs/result.md` must be real
evidence under an approved directory. The helper saves the original proposal so
exact retries remain exact. Use a new key for a new result. Advanced claims and
corrections retain the explicit proposal interface.

## What you get

- A project improvement workflow: diagnose, research, test, route, observe, revise.
- Typed records and explicit relationships, backed by original source captures.
- Project identity checks, bounded retrieval and visible source freshness.
- Conflicts, append-only corrections and historical views.
- Atomic updates, replay receipts and consistent backup/isolated restoration.
- A learning workflow that connects earlier evidence to a later observed result.

Read [the runtime guide](skills/project-memory/references/runtime.md) for commands
and examples, [the improvement workflow](skills/project-memory/references/improvement.md)
for changing project procedures, [architecture](docs/architecture.md) for semantics and limits, and
[research](docs/research.md) for the evidence behind the design.
See [validation](docs/validation.md) for what was actually checked and what remains
unproved.

## Keep expectations precise

This is a small local evidence graph with ranked lexical retrieval and labeled
one-hop relationships. Multi-term discovery deliberately requires more than one
matching term; relevant paraphrases can still be missed. Exact IDs and focused
artifact/error terms are useful fallbacks. It does not implement
OWL, general logical inference, embeddings, automatic transcript extraction or
a distributed multi-agent scheduler. Native memory or one checkpoint file can
be enough for a small task. Use a richer backend when your actual workload needs
it; the skill can work with an existing compatible service.

The runtime is local, but recalled content enters your agent's context and follows
that host/provider's data handling. Source captures and backups may contain
sensitive material. Keep them private; do not commit or upload them automatically.
See [data handling](docs/privacy.md).

The category is established. See [alternatives and fit](docs/alternatives.md) before
choosing another memory store. Generic self-improvement guidance is also widely
available. Our narrower hypothesis is that source checks, retained contrary
evidence, reversible procedure trials and verified later use are useful together.
No comparative productivity advantage has been demonstrated.
Newer code reads original schema-1 alpha stores
without changing them; those stores are read-only with unverified-receipt warnings.
There is no automatic format migration or writable recovery promotion.

## Help make it useful

Run `python3 -m unittest discover -s tests -v` and try the demo. Share small sanitized
reproductions, onboarding problems and measured results—including failures. See
[contributing](CONTRIBUTING.md) and [evaluation](docs/evaluation.md). If the workflow
helps your project, a star helps other people find it.

MIT licensed. Research papers and linked third-party projects retain their own
licenses; no paper text, private project memory or third-party implementation is
bundled.
