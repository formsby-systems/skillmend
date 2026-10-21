# Live host checks

These checks used real local Codex CLI sessions on a synthetic Python project.
They are separate from installer tests, runtime unit tests and agent-operated
reviews. Raw host traces remain outside the distribution because host logs can
contain local paths and account/session information.

## What happened

Host: Codex CLI `0.163.0-alpha.10.2`, model `gpt-6-astra`, Medium effort,
macOS/Python 3.14.5, workspace-write sandbox. Each task started a fresh session
with no previous conversation. Project files, instructions and local memory
persisted. User configuration was isolated. This was a maintainer-operated
integration trial, not an unfamiliar-human study or a matched productivity test.

| Fresh session | Task and observed evidence |
| --- | --- |
| 1 | Fixed a real same-key cross-tenant cache failure, passed four tests, recorded a sourced lesson, and verified backup/historical restoration. The graph was initially empty. |
| 2 | Added bulk lookup. Retrieved the earlier lesson, read the original failing result and tests, reran the changed baseline, and registered consultation before implementation. Eight tests passed. Authored a small verification procedure in the existing project, linked it from the existing instruction owner, rejected a failing control and verified exact rollback in isolation. Persisted the later outcome and procedure. |
| 3 | Added deletion without explicitly naming the skill in the prompt. The prompt did ask for current project instructions and verification. The agent loaded the installed skill, followed the new procedure, queried memory and read the original failure plus the retained procedure before editing. Twelve tests passed. Its attempted procedure consultation exposed a runtime usability gap: only lessons were accepted. It retained that refusal and recorded lesson-only use. |
| 4 | With the repaired runtime, followed the existing procedure without implementation changes. Read the retained sources and current owners, successfully consulted the procedure plus relevant lessons before running twelve passing tests, and bound the later outcome to that exact selection. Earlier failures remained in history. |

The first two sessions used a development runtime snapshot, not the previous
released runtime as a control. Installation manifests pin each tested copy.
The third used the conservative retrieval candidate. The fourth used runtime
SHA-256 `a00ca820613ffe6214eada63551ef959e39e070484996909888ab75ab9d63789`,
including procedure consultation. Do not present the sequence as a before/after performance
comparison. Deployment, procedure reading and successful feature tests are
observable here. Reduced recurring mistakes, wholly spontaneous selection and
net time savings are not established.

Independent review inspected trace order, reran the tests and rehearsed rollback
in a separate copy. The third session is later-task procedure use within this
controlled trial. Its outcome cannot establish that the procedure caused success.
Structured local use receipts do not authenticate the model's reasoning or tools.

## Claude Code status

The official Claude Code package `2.1.305` was installed in an isolated test
location. Version/help and unauthenticated invocation were exercised. Actual
`claude -p` returned `Not logged in`, exit 1, before model execution, with zero
reported model input/output tokens. No authenticated Claude workflow has passed.
The local skill-copy/format checks remain a different, lower evidence level.
The authenticated trial is saved for a later suitable test environment; keep the
failed attempt in the record. Meanwhile, [official behavior research](host-behavior.md)
supports expected format compatibility without relabeling it a live pass.

## Repeat the integration trial

Use an isolated synthetic project with a tiny cache indexed only by `key`, a
same-key/two-tenant failing test, and an existing `docs` result owner. Keep all
provider credentials and raw traces outside the package and project evidence.

1. Install with `tools/install.py` and record the generated installation manifest.
   Use the host's normal authenticated account. Invoke the skill explicitly for
   the first task. Fix the real test failure and preserve one sourced lesson.
2. End the session. Add a bulk lookup requirement and tests. Start fresh, ask it
   to consult prior evidence and test one bounded project verification procedure
   with baseline, falsifier, original-route checks and exact rollback.
3. End the session. Add a deletion requirement and tests. Start fresh with the
   ordinary project instructions and verify whether that procedure is read and
   applied before edits. Preserve failed invocations and missing evidence.
4. Inspect actual trace order, code, tests and outcome artifacts. Check which
   exact source and procedure versions were consulted, source drift, selected
   retrieval rows and receipt bindings. Independently rerun the real entrypoint
   and test rollback in a separate copy. A final summary alone is insufficient.

For Codex, use structured events from `codex exec --json`; for Claude Code, use
its documented print/structured-output mode. Do not use a mode that disables skill
discovery while claiming automatic activation. Explicit invocation and instruction
routing are separate test conditions. Ordinary account, permissions and host
settings still apply.

Official references: [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode),
[Codex skills](https://learn.chatgpt.com/docs/build-skills),
[Claude programmatic use](https://code.claude.com/docs/en/headless),
[Claude skills](https://code.claude.com/docs/en/skills), and
[Claude authentication](https://code.claude.com/docs/en/authentication).
