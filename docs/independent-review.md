# Independent review and repairs

Three agents received separate, bounded assignments without the implementation
conversation: newcomer experience, runtime stress, and competitor/market fit.
They reviewed the initial alpha before changes. These are agent-operated reviews,
not a human usability study or evidence of customer demand.

## Initial judgment

The newcomer completed a real synthetic CSV failure/fix, recorded a lesson,
corrected a wrong interpretation, consulted it before another task and recovered
the original evidence. Its judgment was candid: useful evidence retention, but
too much bookkeeping and unreliable natural task recall for everyday adoption.
The market review found close alternatives and rejected broad uniqueness.

The runtime stress review found one P2: retry receipts were outside the event
integrity commitment. Altering, deleting or adding receipt rows could leave health
checks green while breaking or fabricating replay results. Existing tests had
not caught that failure.

## What changed

- Schema 2 commits receipt key, request hash and receipt body inside each event;
  checks require complete event/receipt correspondence. Original schema-1 data
  remains byte-preserved and read-only with unverified-receipt warnings.
- Retrieval now ranks normalized partial terms, includes replacement contents
  and labeled one-hop authored neighbors, and reports omissions.
- `remember.py` records one sourced item without manual proposal JSON; exact
  retries retain the original prepared proposal. It does not silently rebase.
- `source --text` removes a decoding step. Whole-file freshness remains explicit.

Independent retests confirmed the receipt repair across reads, replay, backup and
restore, including a changed outer backup digest. Eight concurrent identical
writes produced one event. Injected receipt-insert failure rolled back the event
and source. A genuine original-runtime legacy store stayed readable and unchanged.
Across 467 tested packet caps, responses respected their limits.

The helper review separately exercised conflicting/identical concurrent calls,
interruption after proposal publication, malformed pending files and read-only
stores. It identified directory-sync ordering that warranted a small improvement.
Actual host power-loss recovery was not simulated or established.

## Remaining issues after 0.1.0a2

The usability retake found capture and correction discovery substantially easier.
It would now try the tool as an optional evidence-memory alpha on a longer project.
It still rejected broad everyday-productivity claims.

More recall brings noise: `batch image resizing` matched the same CSV batch
records as a relevant import question, solely on `batch`. Matched terms make the
limitation inspectable but do not remove the interpretation burden. Whole-file
changes still require review, live host activation remains untested, and historical
restoration does not resume a writable workflow. Legacy writes need a separately
reviewed migration path; do not erase old memory to get past a refusal.

The fixed synthetic recall set recovered the intended active lesson in 3/20
top-five results before repair and 19/20 afterward, with 8/8 zero-overlap negatives
empty. It was authored before the retrieval repair, not independently sampled.
Follow-up overlapping-topic challenges expose false positives. These are diagnostic
results, not a semantic-retrieval or productivity benchmark. Run
`python3 evaluations/recall.py` and inspect every case.

The next useful evidence is unfamiliar humans returning to a project across
multiple sessions, compared with their compact handoff or existing memory tool.
Passing software checks does not answer whether that benefit exceeds upkeep.

## 0.1.0a3 reassessment

Separate bounded agents implemented retrieval changes, forward-tested the new
project-improvement workflow, and reviewed the other author's code and host traces.
The market reviewer also chose an independent URL-decoder trial and froze a mixed
topic retrieval challenge before seeing the candidate algorithm. All data were
synthetic. These remain agent-operated reviews, with no external human study.

Review found two concrete defects: crowded direct results could bury the corrective
replacement of a highly ranked old lesson, and the optional trial helper could
write auto-loaded instruction paths while claiming inactivity. Replacements now
stay beside their seed. The helper refuses known instruction names and hidden
configuration paths, reports activation as unchecked, and leaves custom loading
rules to the project owner. Independent retests passed. A short minimum-record
example addresses the reviewer's concern that the full template adds paperwork.

Live Codex use found another gap: the runtime could retain procedures but refused
to bind their consultation/use. Active retrieved procedures now qualify alongside
lessons, with a `--record` alias, preserved wire fields and exact replay. Wrong
types, inactive/unretrieved and byte-excluded procedures remain refused. Independent
review verified old-runtime reads and 264 packet-cap/accounting checks.

The more conservative retrieval rule rejects all four known one-word traps but
loses four previously found lessons in the original set. On the frozen independent
set it finds 6/8 expected records and leaves 2/4 unrelated queries empty. The full
[evaluation](evaluation.md) retains every miss and false positive; no net utility
or semantic retrieval gain is established.

The independent forward workflow converted a real synthetic decoder failure into
a tested project procedure, rejected an overbroad control, verified exact rollback,
and used the ordinary entrypoint on a later synthetic input. It needed no graph
or competing owner. The reviewer recommends keeping the helper optional: it copies
a template and does not execute or verify the trial.

The usefulness verdict remains conditional. Source-byte comparison, retained
contrary evidence and bound reuse are a narrow practical combination. Generic
self-improvement guidance already exists elsewhere. Automatic capture, semantic
retrieval and distributed teamwork are stronger in other tools. Use this where
the cost of wrong reuse repays capture and revalidation; that tradeoff has not
been measured in external projects. [Live host checks](host-validation.md) record
actual Codex behavior and the pending authenticated Claude test separately.

## 0.1.0a4: simplify after a matched trial

Independent agents froze the comparison design, prepared unchanged upstream
skills, and reviewed all nine original fresh-session traces. All three methods
accepted 3/3 stages and used the normal verification route in 2/2 later sessions.
The compact map matched the ledger with less observed session effort. The ledger
retained audit evidence but showed no unique avoided mistake. Review exposed
masked memory-operation errors, a frozen-grader type-coverage gap and unequal
visibility of primary skill activation; all are retained in the
[comparison](multi-session-comparison.md), not hidden by aggregate passes.

The default skill now uses the existing map. The ledger is optional. A separate
code reviewer found no blocking findings in the simplification, clearer path
refusals and relocated installed demo. All 57 unit tests, the repository demo
and installed demos for both host directories passed. Path refusal codes and
no-write behavior remain compatible. This does not test Claude inference.

The usefulness verdict remains modest: concise trial discipline can help a project
that lacks it, but incremental value over good instructions and a map is unproven.
Do not add complexity without prospectively selected fresh-session evidence.

Independent review of the map-first retake confirmed all three acceptances,
current-source/skill reads before edits and later route uptake 2/2, without ledger
creation. It also found added backup-copy storage omitted by the method-store
metric. The comparison now reports it explicitly; the retake provides no evidence
of lower upkeep than a map alone.

## 0.1.0a5 read concurrency repair

A synthetic slow-source probe showed that source freshness I/O held SQLite's read
transaction, delaying another writer. Query/explain now detach the validated view
and source path/hash metadata before external I/O. An independent reviewer ran
all 58 tests, reproduced both old-runtime failures, and checked concurrent
correction, changed source bytes, full-prefix integrity refusals even for earlier
as-of reads, plus consultation atomicity and exact replay. No blocking finding
remained. This is a specific lock repair, not general latency or learning proof.

The unchanged core also passed three new, prospectively frozen task exposures:
accepted work already covering the request, a changed contract, and an unrelated
valid feature. An independent reviewer reran CLI acceptance, inspected trace
order and edits, and checked retained rollback equivalence. No duplicate production
implementation or false block was found. Prior owners/current sources informed
the decisions. Raw churn includes harness installation and must exclude that
when describing user upkeep; evidence CSVs and rollback copies still count.
The result supports keeping the core short in these cases, not a general benefit
over a good map or a reason to claim automatic project-wide integration.

## Optional integration acceptance

The improvement reference now makes source-bound decisions, content checks at
the affected action boundary, valid no-match work, interrupted retries and
partially completed publication explicit acceptance cases for project adapters.
Lesson admission and selection of a verified recovery snapshot are separate
outcomes; successful storage alone does not establish a complete learning loop.
These are integration criteria, not a bundled adapter, new runtime capability or
productivity benchmark. The core skill and runtime remain unchanged.
A synthetic regression also checks that a source changing after consultation
does not rewrite the saved retrieval or prevent truthful historical closeout;
current retrieval still requires a fresh applicability check.

The optional workflow now also names interruption recovery, an asynchronous
collection owner/trigger/deadline, and prepared admission or reasoned deferral.
These clarify project handoffs; no scheduler, dispatcher or automatic publisher
is included. Two fresh-session probes of the preceding instructions support
retaining the core: result/scope reconciliation worked in both, with one frozen
artifact non-acceptance for additional relevant tests. The evaluator mismatch is
retained separately from behavioral correctness; future protocols must disclose
real constraints. No measured benefit is attributed to the new reference text.
