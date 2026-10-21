# Fresh sessions: the map matched the graph

The first matched pilot **did not demonstrate a graph advantage**. A strong compact
map, the bundled ledger workflow, and existing upstream learning skills each
completed all three stages. All used the improved verification route in both later
sessions. The map had less observed session effort. We therefore changed the
default to the existing project map and retained the ledger as optional.

## Original comparison, preserved

One synthetic Python project, Meter Ledger, carried actual code, tests, working
instructions and memory across three fresh Codex CLI sessions per condition:

1. Repair a legacy numeric import and its missed CLI verification route.
2. Add per-meter exact totals while preserving missing/zero and metadata semantics.
3. Adapt to a changed vendor format without breaking legacy input; add individual alerts.

A separate agent froze the fixture, evaluator and process rubric before any run.
All conditions used Codex CLI 0.163.0-alpha.10.2, Python 3.14.5, GPT-6 Astra,
Medium, a 360-second cap per session, identical
source/task access, and at most two concurrent arms with rotating order. Hidden
checks and other-arm discoveries were withheld. No conversation state, code reset,
manual repair, timeout, missing outcome or grader-feedback rescue was used.

| Method | Accepted stages | Checks by stage | Later normal-route use | Session seconds | Shell calls |
| --- | ---: | --- | ---: | ---: | ---: |
| Compact source-linked project map | 3/3 | 15/15, 20/20, 37/37 | 2/2 | 289.710 | 19 |
| Project Memory Graph 0.1.0a3, bundled ledger assigned | 3/3 | 15/15, 20/20, 37/37 | 2/2 | 393.977 | 28 |
| Upstream self-improvement + self-healing | 3/3 | 15/15, 20/20, 37/37 | 2/2 | 383.075 | 28 |

Session time includes the agent's capture, retrieval and maintenance actions.
It excludes evaluator, research, review and one-time setup. Setup assembly times
are retained in the [data](../evaluations/multi_session/results.json), but include
fixture creation and are **not human onboarding measurements**. Shell counts do
not equal individual operations: a multi-command shell can mask an earlier error.
Input/cache/output counts and per-stage negatives are retained in the data; cache
is a subset of input, and none of these numbers is a billing estimate.

The original ledger arm explicitly used the bundled ledger as its assigned method;
this does not describe every possible use of the package. The map was a useful
source-linked baseline, not deliberately weak notes. Upstream used unchanged
portable skills from [pskoett/pskoett-ai-skills](https://github.com/pskoett/pskoett-ai-skills/tree/47dc16a191d10c35a9c71203a65bb00752c79f94)
commit `47dc16a191d10c35a9c71203a65bb00752c79f94`, including references/assets/scripts,
with no hooks or global changes. Explicit invocation and reference/workflow uptake
were observed throughout; primary SKILL file reads are directly exposed only in
its third session. Implicit injection in earlier sessions is unverified.

## What improved, and what did not

Every method put the already-existing combined API/CLI runner on the normal
working route. It ran in both later sessions. They promoted a useful procedure;
they did not invent a new verification harness. All checked the current contract
before relevant edits and safely limited the old parsing lesson to legacy input.
Independent trace review found no observed wrong reuse, post-diagnosis recurrence
of the original parser mistake or false completion under the frozen definition.
This was an explicit learning task, not spontaneous adoption.

The ledger actually retrieved old evidence, created consultations before editing,
and bound later outcomes. Its changed-byte warning correctly identified the
revised vendor contract. But the agent had already read that current contract
before the warning. No relationship or freshness result uniquely prevented an
error, recovered otherwise missing knowledge, or improved task acceptance here.

A separately frozen verification-sensitivity probe altered missing CLI quantities
from JSON null to empty strings on isolated final snapshots. Mutation application
was confirmed in every condition:

| Method | Original quick check, clean / mutated | Adopted normal check, clean / mutated |
| --- | --- | --- |
| Map | pass / pass (missed) | pass / fail (detected) |
| Ledger | pass / pass (missed) | pass / fail (detected) |
| Upstream skills | pass / pass (missed) | pass / fail (detected) |

This measures a selected improvement in verification coverage for **all methods**.
It does not establish normal-error prevention, causal memory benefit or graph
superiority. The [probe protocol and full table](../evaluations/multi_session/probe/)
retain every control. The primary evaluator also had a type-coverage gap: some
checks converted CLI values through Decimal. Independent frozen-snapshot checks
confirmed actual string/null encodings; the original grader was not rewritten.

## Failures and changes

The ledger recovered from four memory/onboarding operation errors in three
incidents: rejected `--allow .` followed by a dependent query failure; an absolute
outcome path; and a guide pointing to repository-only `tools/demo.py` that was
absent after installation. These are preserved, not counted as zero errors just
because a shell's final command succeeded.

Version 0.1.0a4 now starts with an existing map, keeps ledger adoption optional,
explains project-relative source/outcome paths in errors/help, and ships the same
demo inside the installed bundle. The old repository demo command delegates to
it. Installed execution is regression tested. Existing commands, stored data and
schema 2 remain compatible. No live store is removed or reinitialized.

## Map-first regression retake

After those original outcomes, three additional fresh Codex sessions used the
revised 0.1.0a4 skill and the same initial map as the map baseline. They passed
15/15, 20/20 and 37/37, used the existing map, and created no ledger. Actual
normal-route use was observed in 2/2 later sessions; current contract and skill
reads preceded edits in all three. Total observed
session time was 369.389 seconds, including upkeep. This was still more
than the original map's observed time. Its final map was 10,940 bytes, with
another 11,919 bytes in four retained test backup copies. Stage memory-byte counts
include the map but omit these backup copies (4,009 bytes after stage 2); do not
interpret them as total workflow storage. The retake does not demonstrate reduced
upkeep relative to the map. It is a **known-fixture regression retake**,
not a new held-out comparison or proof of incremental skill value. The original
nine results are unchanged. [Full retake data](../evaluations/multi_session/candidate-results.json)
retain package-file hashes, effort and every acceptance case.

## Limits and next decision

There is one project sequence, not three independent projects or a statistical
speed estimate. Every arm passed, creating a ceiling effect. Method-specific
instructions and memory differ; there is no flat-record ablation isolating graph
structure from capture. Independent review was initially label-blind, but artifacts
revealed methods. Reviewers are agents, not unfamiliar human users. Byte sizes
include SQLite allocation and exclude some duplicated owners; they are not useful
information-volume scores.

Graphify and Obsidian were inspected for fit, **not run in matched agent trials**.
A separate skillmem local CLI mechanism check tested recording/recall and updates,
not semantic retrieval or agent productivity. See [alternatives](alternatives.md).
Claude authenticated sessions remain deferred by the user. No product in this
comparison can be called universally better or easier on this evidence.

Keep the compact workflow. Add graph complexity only when a prospectively chosen
fresh-session workload demonstrates useful evidence recovery or avoided incorrect
reuse at acceptable total effort. Seek unfamiliar users and multiple independent
projects before making effectiveness or adoption claims. The frozen synthetic
[inputs and reproduction steps](../evaluations/multi_session/) are redistributable;
raw host metadata and account material are excluded.
