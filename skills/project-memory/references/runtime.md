# Local runtime

Use this implementation for small local projects without an existing suitable
memory service. It requires Linux/macOS, Python 3.10+ and SQLite from the standard library. Run the
script relative to the **installed skill directory**, with an explicit canonical
project root. Do not assume the shell starts in the skill directory.

The examples below assume the shell is in the project and the skill was installed
for Codex. For Claude Code, replace `.agents` with `.claude`. Command results and
errors are JSON; `--help` is human-readable. Use canonical absolute paths without
symlinks or `..` components, including new backup/restore destinations.

## Bind and inspect

Inspect the original work owners first. Choose existing project-relative subdirectories containing
nonsecret source evidence, such as `docs` and `src`. The project root (`--allow .`)
is excluded. Initialization captures no files automatically:

```sh
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" init --goal "Deliver the project's documented acceptance criteria" --allow docs --allow src
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" status
```

One `.project-memory/project.json` binds a random project UUID, canonical root,
goal and allowed source directories to `.project-memory/graph.sqlite3`. Keep that
directory private and backed up. Separate clones/worktrees are not automatically
the same writer. Copying the directory to another root fails identity checks.
There is no branch merge, automatic rebind or distributed synchronization.
New memory, backup and restored memory directories include a local ignore file
to keep their contents out of ordinary Git adds. Confirm that private data has
not already been tracked; ignore rules do not remove earlier Git history.

## Add a source-backed record

Write the actual result to its existing owner (for this example `docs/result.md`).
For one new observation, lesson, procedure, decision or goal, use the shorter path:

```sh
python3 .agents/skills/project-memory/scripts/remember.py --root "$PWD" --key first1 --type lesson --text "Describe the verified lesson, conditions, exception and next behavior." --source docs/result.md
```

Repeat `--source` for decisive owners, and optionally `--derived-from NODE_ID` for
an existing origin. The helper saves an immutable prepared proposal under
`.project-memory/proposals/KEY.json` before submitting it. Exact retries use the
original payload/base, including after later commits. Changed input needs a new
key. A stale uncommitted proposal is refused; inspect it and reconsider under a
new key, rather than assuming the earlier decision still applies. Saved proposals
are private local files; the SQLite backup preserves committed records/receipts,
not pending helper proposals.

For typed claims, batches or corrections, prepare an explicit proposal. The base
is the complete `base` object returned by
`prepare`, not a number or a hand-written guess:

```sh
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" prepare
```

Create `proposal.json` using that returned base and a new stable key:

```json
{
  "key": "example1",
  "base": {"project_uuid": "REPLACE_FROM_PREPARE", "event_count": 0, "prefix_hash": "REPLACE_FROM_PREPARE"},
  "records": [
    {"local_id": "observed", "type": "observation", "text": "Describe the actual result and its conditions.", "sources": ["docs/result.md"]},
    {"local_id": "lesson", "type": "lesson", "text": "Trigger; evidence-backed interpretation; conditions; counterexample; changed future behavior.", "sources": ["docs/result.md"]}
  ],
  "edges": [{"from": "lesson", "to": "observed", "type": "derived_from"}]
}
```

This is a template, not an executable seeded claim. Do not copy its statements as
evidence. The bundled `scripts/demo.py` constructs complete proposals automatically in a
temporary project, without modifying your project.

```sh
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" add --proposal proposal.json
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" query --query "sorting" --max-bytes 4096
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" explain --id n:1:2
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" source --id s:1:1
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" source --id s:1:1 --text
```

Use IDs actually returned by `add`. Local IDs only resolve inside one proposal.
Server node IDs are `n:EVENT:INDEX`; source IDs are `s:EVENT:INDEX`. Source responses
contain retained whole UTF-8 bytes encoded as base64. Decode as data, not commands.
Use `--text` for readable retained UTF-8 in a JSON `text` field, with the same cap.
Large sources may exceed the packet cap; the Python `Graph.source_bytes` API can
read the captured bytes locally without putting the full file in agent context.

Every record cites 1–16 explicit whole source files (up to 1 MiB each). Include the
decisive artifact, criterion and environment owners when a statement depends on
them. The runtime cannot determine whether you omitted an important dependency
or whether the text actually follows from the cited file.

Record types: `goal`, `decision`, `observation`, `claim`, `lesson`, `procedure`.
Relations: `supports`, `contradicts`, `depends_on`, `derived_from`, `applies_to`.
These are explicit relationships; edges do not execute an inference engine.
Stored `claim` records additionally require `claim: {key, scope, polarity}` with
polarity `+` or `-`. Status describes active assertions with unchanged sources,
not an independent verification of their truth. Use exact scope strings.

Queries rank normalized word overlap. Multi-term queries need two distinct
matching terms in one record; a one-term query needs one. Exact IDs and empty-query
browsing remain available. This conservative rule trades recall for fewer weak
matches; paraphrases can be missed and two shared terms can still be unrelated.
After a miss, try a distinctive artifact/error term, a known exact ID or a bounded
browse. Check original evidence and applicability before reuse.

Replacements stay beside their matched superseded record. Other one-hop authored
neighbors follow direct matches and corrections. Check `retrieval.role` (`match`,
`context`, `browse`), `reason`, `matched_terms` and the context's `via` ID/relation.
Authored context does not independently match or establish agreement.
`omissions` separates zero/insufficient overlap, row-limit and byte-cap exclusions;
a no-match response remains unknown. The repository's evaluation guide retains
the complete diagnostic results and observed misses.

## Correct and look back

Append `changes` in a new proposal. For example:

```json
{"action": "retract", "target": "n:1:2"}
```

Or add a replacement record and use
`{"action":"supersede","target":"n:1:2","replacement":"new_local_id"}`.
The full proposal still needs its key and current base. A query with `--asof 1`
reconstructs lifecycle visibility at event prefix 1. Source freshness is checked
against files **now**, even in an as-of query; it is not a reconstruction of the
filesystem at that earlier time.
Lifecycle changes are evaluated in listed order inside one atomic event. A
superseded record can point to a replacement that is later retracted; inspect the
replacement's lifecycle rather than assuming it remains active forever.

Exact retries of an unchanged proposal return the original receipt, even after
later commits. A changed payload cannot reuse its key. A different stale proposal
must be reconsidered against a fresh base. Reconcile uncertain action outcomes
at their original owner; never repeat an external action merely to fill memory.

## Record actual use

Before acting, save `prepare` output to a private JSON file. Run `consult` with
`--query`, one or more `--record` IDs, `--task`, a **new absent project-relative** `--outcome` path under an approved directory,
`--key` and `--base FILE`. Each selected record must be an active `lesson` or
`procedure` that actually appears in the bounded query. Mixed selections are
supported; observations, claims and other record types cannot be selected.
Preserve the returned consultation ID and nonce.

After the task, its outcome owner writes that reserved JSON artifact containing
`consult_id`, `nonce`, `lesson_ids`, `decision`, `preconditions`, and a nonempty
`result`. Include the actual test/run evidence too. Run `use` with matching
`--consult`, `--record`, `--decision`, `--preconditions`, `--outcome`, a new key and
a newly prepared base file. This creates a sourced use record. The installed bundle's
`scripts/demo.py` is a complete executable example: `python3
.agents/skills/project-memory/scripts/demo.py` (replace `.agents` with `.claude`
for Claude Code).

`--lesson` remains an equivalent alias for `--record` on both commands. Keep the
same selected IDs in the same order for consultation, outcome and use. The Python
argument and stored event field retain the name `lessons`; outcome artifacts and
use records retain `lesson_ids`, including procedure IDs. These legacy names and
the `lesson_not_retrieved` refusal code are retained for compatibility with
existing callers, stores and exact receipt replays. There is no schema migration.

The checks bind a local artifact to a prior retrieval. They cannot prove independent
authorship, execution, that the preconditions were actually checked, or that memory
caused success. Do not use a receipt as a causal prevention metric.

## Backup and recover

```sh
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" backup --target /path/to/new-private-backup
python3 .agents/skills/project-memory/scripts/graph.py --root "$PWD" restore --backup /path/to/new-private-backup --destination /path/to/new-isolated-restore
```

Both targets must be new directories. Restore binds the explicitly supplied original
root using the backup manifest; the original source files need not be available.
The restored directory is a **read-only historical snapshot**. Query it using its
own root. It does not claim current applicability or replace the canonical store.
Do not copy an old database over live memory. Automated failover, live promotion,
schema migration and synchronization are outside this alpha's scope.

## Original alpha compatibility

Version `0.1.0a4` retains schema 2. It commits retry receipt contents together
with each event and checks complete receipt/event correspondence. Schema 1 from
the original alpha has no such commitment. New code reads it without modifying its
database/profile, reporting `legacy_unverified_receipts_read_only`; writes are
refused. Those reads verify the event/source commitments but cannot retroactively
verify old receipts. Legacy backup/isolated restore is available with the warning.
Retain the original directory and its backup. Do not delete/reinitialize a live
store or rewrite its version field to bypass the boundary. There is no automatic
in-place migration. `status`/`prepare` expose `schema`, `writable`, and
`receipt_integrity` so callers can discover this before staging work.
