# A small evidence graph

The runtime is one local SQLite ledger and a derived view, packaged inside an
Agent Skill. It does not replace project requirements, a scheduler, a result
ledger or operational permissions. Start by deciding which questions and source
owners matter for your project. A graph is useful only if those distinctions help
the next decision.

## Model and questions

| Representation | Question it answers |
| --- | --- |
| Project profile | Which project, canonical writer, goal and source directories? |
| Observation | What result was reported, with which original evidence? |
| Claim with key, exact scope and polarity | Which same-scope assertions agree or conflict? |
| Lesson | What interpretation should change a later decision, under which conditions? |
| Procedure | Which reusable steps and verification obligations were documented? |
| Typed edge | How did the author connect these records? |
| Consultation and use | Was a selected lesson or procedure retrieved before a later outcome artifact? |
| Lifecycle event | Which record was retracted or superseded, and when? |

Records and edges are explicit authored data. `supports` is an asserted evidence
relationship, `derived_from` records a stated origin, `depends_on` identifies an
authored dependency, `contradicts` identifies a reported opposition, and `applies_to`
provides a scope association. None runs a logical rule, propagates truth or grants
permission. Types constrain the record structure; the runtime does not semantically
assess prose or automatically invalidate a downstream record from its edges.

Important dependency owners must be included in the record's own source list.
The skill requires that assessment; the runtime cannot discover missing evidence,
verify its meaning or establish source authority by predicate. It is a small
property/evidence graph, not an implementation of RDF, OWL, SHACL or a truth
maintenance calculus.

## Distinguish the checks

1. **Structure:** are required fields, types and references valid?
2. **Integrity:** do retained bytes match their event commitments?
3. **Freshness:** do selected whole source owners still contain those bytes?
4. **Evidence assessment:** do those sources support this interpretation now?
5. **Authority:** may this agent take the proposed action?

The runtime implements the first three checks. The project workflow owns the
last two. Unchanged bytes are not proof. A selected source can omit the criterion
that would change the answer.

For a claim key and exact scope, active assertions with unchanged sources produce
`supported` (+), `refuted` (-), `conflict` (both), or `unknown` (neither).
These labels describe the stored assertion set, not objective verification.
Missing, changed, unavailable and historical-only owners remain explicit. No
retrieval hit establishes neither falsehood nor completeness. Retraction and
supersession are lifecycle changes, separate from source freshness.

As-of reads reconstruct the ledger at an event count. They retain the original
captured evidence but check source freshness against the present filesystem.
They do not reconstruct historical filesystem state or implement valid-time
interval reasoning. Recorded event timestamps do not authenticate real-world time.

## Storage and concurrency

Each operation revalidates profile/store project binding, the complete event
prefix and retained source commitments. Writes acquire SQLite's immediate write
transaction, check the complete proposed base, validate references and source
captures, and commit the event, captures and receipt together. Schema 2 places
the receipt key, request hash and reconstructible body inside the hashed event;
every read/write checks exact correspondence with the receipt table, including
missing and orphan rows. Schema-1 receipts cannot be verified retrospectively;
those original alpha stores remain unchanged and read-only with explicit warnings.
Exact payload
replays are resolved before stale-base refusal. A new stale proposal is refused.

Read-only query/explain operations detach their validated event view and source
path/hash metadata in one SQLite transaction, then close it before reading current
source files. Slow source I/O can still stall that reader, but no longer holds a
SQLite read transaction against another writer. The answer retains its original
`asof` event prefix even if a correction commits meanwhile; source freshness is
observed afterward and is not a filesystem snapshot. Consultation is a write and
keeps retrieval plus its receipt atomic in the original write transaction; write
operations can still wait on source I/O. No WAL or schema change is required.

The canonical root is the only writer. Copying a database/profile into a different
clone or worktree is not a merge or a new writer. This alpha provides no shared
remote service, multi-host locking, live migration or automatic rebinding. Use
storage appropriate to those requirements instead of placing SQLite on a shared
cloud/network filesystem and assuming it becomes a distributed system.

Every source is a selected whole regular UTF-8 file under an approved directory,
with path, retained bytes and digest. Sources are never executed. POSIX descriptor
opens refuse symbolic links and nonregular files. Credentials and internal paths
are restricted, with conservative content screening. These controls are not an
exhaustive secret detector or a defense against a malicious process under the
same OS user.

## Retrieval and availability

Retrieval uses exact IDs and ranked normalized word overlap. Multi-term discovery
requires two distinct terms in one record; single-term discovery requires one.
This is lexical abstention, with an explicit precision/recall tradeoff.
Replacement contents stay beside their matched superseded record and one-hop
authored neighbors can also appear, with a reason and originating ID.
This is graph-assisted lexical discovery, not semantic matching or inference.
Even two-term overlap may return unrelated records; inspect matched terms, the
match/context role and conditions. Relevant paraphrases can be missed.
Explain returns the requested record and adjacent authored edges. Source reads
return original bytes, optionally as readable UTF-8 JSON with `--text`.
All three CLI responses have a configurable byte cap; oversized indivisible
explanations/sources fail explicitly. Query omissions set `truncated`.

The complete prefix and captures are verified on every operation. Query freshness
currently scans all visible records' source owners, caching paths for that read.
This favors inspectability over scale. Output bounds do not imply a latency bound.
Cold cloud files, network mounts and OS I/O may stall; the alpha provides no hard
filesystem deadline or automatic fallback. Keep canonical memory on reliably
available local storage, use caller timeouts, and treat unavailable current state
as unknown. A historical restore cannot establish current applicability.

## Learning and recovery

Consultation records the actual bounded query and selected active lesson/procedure IDs,
reserving an outcome path that does not yet exist. A later use captures an artifact
binding that consultation, nonce, exact lesson list, decision, preconditions and
reported result. The `--record`/`--lesson` aliases preserve existing wire fields
and receipt replay. It cannot authenticate execution or prove causal benefit.

Backup uses SQLite's online backup, checks the copied prefix and integrity, and
records a manifest with its watermark. Restore creates a new read-only historical
directory; it does not overwrite live memory. Backups still need off-device
protection appropriate to your data. See the runtime guide and privacy document.
