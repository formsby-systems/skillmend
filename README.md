# Skillmend

**Project learning for coding agents.**

Turn a real project result into a tested procedure the next session can use.
Start with your existing project map, investigate one demonstrated gap, test a
small improvement, and keep the evidence and rollback. Use with Codex, Claude Code
or other Agent Skills hosts.

**Experimental alpha, previously Project Memory Graph.** The first matched trial found
no graph advantage: a compact map, our ledger workflow and an existing learning
workflow each passed all three stages. We made the map the default. The ledger
remains optional for retained source evidence and audit history.
[Read the comparison](docs/multi-session-comparison.md).

## Give it to your agent

Requires a host that can read local skill files and Python 3.10+ for the included
installer. The optional ledger requires Linux/macOS with `sqlite3`; no graph
server, API key or telemetry.
Your coding agent still needs its normal account access.

```sh
git clone https://github.com/formsby-systems/skillmend.git
cd skillmend
python3 tools/install.py --agent codex --project /path/to/your/project
# Or: --agent claude / --agent both
```

Open **your target project**, rather than this checkout, and start a new agent
session after installing. Invoke `$project-memory` in Codex or `/project-memory`
in Claude Code. The technical
skill name stays compatible with earlier installs while the product is Skillmend.

```text
Use the project-memory skill. Read our existing project map and original evidence.
Look for a demonstrated workflow gap, test the smallest project-owned improvement,
and put an accepted change on the route the next session actually uses. Preserve
failed trials, conditions and rollback. Keep the simplest memory method that helps.
Report when the evidence does not justify a change.
```

Installation preserves existing instructions, refuses overwrites and creates no
memory store. [Compatibility and rollback](docs/compatibility.md) explains ongoing
routing, upgrades and removal. For recurring use, review and merge its short
routing instruction into the project's existing `AGENTS.md` or `CLAUDE.md`.
Installation leaves that step to you. Codex has real fresh-session tests. Claude's loading
behavior is researched; authenticated sessions are deferred, not reported as tested.

## Try two sessions on a sample project

From this checkout, create an isolated synthetic project and install the skill:

```sh
skillmend_trial="$(mktemp -d)"
python3 evaluations/multi_session/fixture.py 1 "$skillmend_trial"
python3 tools/install.py --agent codex --project "$skillmend_trial"
```

Open the printed project folder in your agent and start with:

```text
Use $project-memory to complete TASK.md. Preserve the actual results and one useful
lesson in the existing project files. Test any procedure change and leave a compact
handoff with its conditions and rollback.
```

End that conversation. From the Skillmend checkout in the same terminal, supply
the next task without replacing the agent's code, tests or notes:

```sh
python3 evaluations/multi_session/fixture.py 2 "$skillmend_trial"
```

Start a fresh conversation in the same sample folder: “Complete TASK.md using the
project's working instructions and current evidence. Verify the work and report
actual results.” Check whether it reads the handoff before editing and runs the
adopted verification procedure. Merely writing a lesson is not later use.

This is a known synthetic walkthrough, not a new effectiveness benchmark. No
database is required. The [comparison](docs/multi-session-comparison.md) retains
the map baseline and negative results. Run these fixture commands only on the
sample project; use your own existing work owners when adopting the skill.

## How it works

1. Read the current goal, work owners, map and decisive original sources.
2. Diagnose one failure or reusable success; name the evidence and conditions.
3. Test a small procedure, check or skill change against a baseline and regressions.
4. Put it on the normal working route, retaining an exact rollback.
5. Observe actual use and outcomes in a later session. Keep negatives and count upkeep.

A compact source-linked map is enough to start. The skill adds a disciplined trial
and later-use workflow, not a requirement to maintain another database. It can
improve project-owned procedures under the project's existing authority; it grants
no new permissions and installs no hooks or background work.

[The skill](skills/project-memory/SKILL.md) and
[improvement guide](skills/project-memory/references/improvement.md) define the
workflow. [Evaluation](docs/evaluation.md) explains how to test its value.

## Optional evidence ledger

The bundled standard-library SQLite runtime retains selected source bytes,
changed-byte warnings, typed records, authored links, append-only corrections,
consultation/result bindings and read-only historical recovery. Compare its upkeep
with your map before adopting it. Concrete adapters to other memory services are
not bundled.

Try its isolated synthetic failure → correction → later-use demo:

```sh
python3 tools/demo.py
```

The installed bundle also includes `scripts/demo.py`; it runs independently of
this checkout. See [the runtime guide](skills/project-memory/references/runtime.md)
for initialization, short lesson capture, commands and backup. Keep selected
sources and memory private. [Data handling](docs/privacy.md) describes the limits.

## What the evidence supports

The nine-session comparison observed equal accepted work and later route use,
with less session effort for the map. It exposed setup/path/demo friction we
repaired. This is one synthetic project sequence, not a productivity estimate or
proof that any tool prevents mistakes permanently. The graph's changed-source
warning worked, but the current contract was already read before that warning.

Lexical ledger retrieval still misses relevant paraphrases and can return weak
matches. It provides no semantic inference or model training. Schema-1 stores
remain read-only; schema 2 is unchanged. No automatic migration or writable
recovery promotion is offered.

Use [alternatives and fit](docs/alternatives.md) to choose between existing maps,
learning tools, Graphify, Obsidian and this workflow. We have not demonstrated
superiority over those products. Our testable proposition is a small, reversible
project learning loop with observable later use; its incremental value over good
project instructions remains unproven.

## Help test it

```sh
python3 -m unittest discover -s tests -v
python3 tools/demo.py
python3 evaluations/recall.py
```

Share sanitized onboarding failures, failed trials and later-use outcomes. See
[validation](docs/validation.md) and [contributing](CONTRIBUTING.md). No external
user study has been completed.

## Who wrote what

AI coding tools wrote most of the code and documents here. I set the question (does a graph help a coding agent beyond a plain project map?), chose the test design, decided to make the map the default after the graph showed no advantage, and reviewed the results. The negative findings stay in the repository on purpose.

MIT licensed. Linked projects and papers retain their own licenses; no private
project material or third-party implementation is bundled.
