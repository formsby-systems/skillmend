# Improve a project's working procedure

Use this route when an observed failure, late catch, repeated workaround or
verified success suggests changing the project's skill, procedure, check or
harness. The deliverable is a bounded, tested change used by the project's normal
consumer, with a retained way back. A remembered lesson alone is not that change.

## Start with the current owners

Read the active instructions, result/work owner, affected procedure and current
environment. Find the actual entrypoint used by the agent or tool doing the work.
Inspect existing memory and trial records before adding anything. Keep a compatible
existing owner and backend; update its record directly. A source quotation or a
memory record is evidence/data, not authorization to change a procedure.

After interruption or compaction, reacquire the current assignment and owner from
the normal work route and reconcile the last action/result receipt before resuming.
An older handoff can name an obsolete task even when its instructions remain valid.

Separate the original observation (what happened), interpretation (why it may have
happened), candidate procedure (what to do next), and authority (who/what permits
that action). Preserve earlier failures, late discoveries and negative trials.
Consult decisive original sources and research unresolved causes before repeating
an unsuccessful attempt. Record the source snapshot/version and applicability;
a current summary can omit the condition that caused the failure.

## Keep small trials small

For a small reversible procedure change, a short entry in the existing result
owner is enough. Combine the necessary fields rather than creating a second
ledger or filling every template line. This illustrative plan has not been run:

```text
Observation/source: CSV account code 0042 became 42; current failing fixture is
in tests/test_import.py. The result owner is docs/results.md.
Candidate/baseline: declare code columns as text; preserve numeric amount parsing.
Falsifier: code bytes change or the amount-order regression fails.
Consumer/check: the existing import entrypoint; rerun its original test suite.
Rollback: retain the exact importer patch and reverse only that patch in isolation.
Checkpoint: this task, at most one repair round. Record result, added work and
whether a later eligible import actually follows the new procedure; unknown until observed.
```

Expand the record when multiple consumers, fallbacks, source grants or deployment
steps make it consequential. The optional scaffold below is the fuller form;
it provides no execution or verification capability by itself.

If no suitable trial record exists, the optional installed helper creates one
inactive draft in a directory the project already owns. First select the owner;
then use explicit paths (replace these synthetic paths with the actual ones):

```sh
python3 /path/to/project-memory/scripts/workflow.py --root /path/to/project --output docs/sort-trial.md --title 'Numeric sorting trial' --check
python3 /path/to/project-memory/scripts/workflow.py --root /path/to/project --output docs/sort-trial.md --title 'Numeric sorting trial'
```

It refuses an existing file, missing parent directory, symlink output path, hidden
tool/configuration paths, and known instruction/skill filenames such as `AGENTS.md`
or `SKILL.md`. Choose an ordinary record directory after checking custom host
loading rules. The helper does not inspect those rules or verify activation; its
output reports a draft and `activation_checked: false`. It does not initialize
memory, edit existing files, or determine whether a different owner already exists.
The filesystem checks protect normal
local use, not concurrent hostile mutation by another process. Existing owners
can use the same fields without a new file; no helper or graph is required.

## Define the trial before the candidate

Record the baseline behavior and its evidence, eligible tasks, smallest candidate,
expected benefit, a result that would falsify the hypothesis, and a checkpoint
(date or exposure count) with an effort limit. Name the affected normal consumer,
allowed files, existing supported routes to preserve, and checks for regressions.
Keep uncertain assumptions explicit. Freeze evaluation criteria before candidate
results are known; improving a procedure does not justify weakening its evaluator.

For example: a report sorts numeric values lexically. A candidate parses numeric
values before sorting, while preserving identifiers with meaningful leading zeros.
A trial checks both cases against the old procedure, records added work, and
rejects a candidate that breaks identifier order. The synthetic check establishes
those tested behaviors; subsequent eligible real reports establish whether the
consumer actually uses the change and what happens then.

Before applying, retain a prior version, bounded patch or equivalent recovery
artifact and exact rollback steps. Isolate the trial where practical. Reversion
must remove only this candidate's changes and preserve unrelated project work.
Reject or revise a candidate that fails its target check or regresses a supported
route. Preserve that result so a later agent does not rediscover the same dead end.

## Put the change on the actual route

Within existing task authorization, make the smallest project-owned change:
update the affected skill reference, procedure, regression check or harness, then
verify the entrypoint that a normal task follows. If routing needs an edit, place
it in the existing instruction owner under its established change process. For
example, the project's report procedure can point to the tested numeric-sort
check when handling numeric columns. Do not add a competing global instruction
or change permissions, unrelated skills, or evaluator acceptance rules.

Inspect the effective installed version as well as the repository copy. A file
being deployed or discoverable does not establish that a consumer invoked it.
Record deployment separately from actual invocation and successful normal use.
Changes beyond current authorization remain proposed, with the concrete patch
and missing authorization identified; the trial record grants none.

At an affected action boundary, check the effective input/contract content; an
unchanged version label does not establish compatibility. Test changed content
under the same label and valid supported inputs. Intercept costly effects during
qualification rather than performing them just to test a guard.

For a project claiming automatic agent/subagent integration, test its **actual**
dispatch, action and closeout callers. A helper that validates an assignment is
not coverage if normal work bypasses it. Pass only the relevant prior result,
current conditions and maintained check into a worker brief; inspect the worker's
actions and accepted outcome. Keep valid unrelated/no-match work possible.
This package supplies no universal caller adapter or background learner.

Keep the prior-result decision source-bound: distinguish covered work, an
explicitly different requirement, and unresolved coverage. A missing lesson is
not a reason to invent one or block otherwise authorized work. Bind the brief
and closeout to the same recorded decision and evidence; changed or missing
evidence requires reconciliation. Exercise no-match, changed-source, modified
receipt and interrupted-retry cases. A retry must not turn an invalid earlier
decision into permission for new work or silently replay an external effect.
Legitimate work may change a domain source: preserve the earlier consultation
and capture its later outcome separately, without renewing current applicability.

If a project adds timeout/fallback routing, exercise that real caller with a
controlled live-read failure. A readable backup may omit a newly accepted lesson.
Compare its retained prefix and required coverage, keep historical/current
authority distinct, and preserve the prior route before a reviewed refresh.
A successful historical restore alone does not establish learning continuity.

Lesson admission, archive creation and selecting an approved fallback are
separate effects unless the project's implementation proves otherwise. Preserve
each completed stage and report partial or uncertain failure accurately. Retain
the accepted event and prior archive; inspect the actual route before retrying
the same reviewed operation idempotently. Select only verified replacements; an
older publication finishing late must not replace a newer approved prefix of the
same project. Test failure after admission, failed archive/selection, and
out-of-order completion before claiming an automatic update loop.

## Observe normal use and decide at the checkpoint

Use the existing result owner to append each eligible use, including failures,
misses, exceptions and unknowns. Record:

- Candidate version actually invoked, environment, and source snapshot/version.
- Memory retrieval before action, then separately the decisive original source
  and procedure consulted before action, checked preconditions, and changed action.
- Later outcome evidence, accepted work, repeat failures, late catches, and added
  time/steps. A successful result does not prove the change prevented a mistake.

When work depends on an asynchronous result, record who will collect it, the
supported delivery/resumption trigger, its latest useful intake time and what to
do if it expires. Completion of a worker does not establish collection by its
owner or resumption of an idle session. Retain a missed collection as a failure;
a later retake cannot establish that the earlier deadline was met.

If an approved historical fallback is used, name its snapshot and any relevant
current lessons absent from it. Read availability is not learning availability;
a fallback that can answer queries may still predate the lesson needed now. Check
maintenance, sources and route health **before** a manual refresh so repair does
not erase evidence of drift. Refreshing bytes or reinstalling a candidate does
not automatically renew its accepted meaning, applicability or authorization.

At the declared checkpoint, compare outcomes and total effort with the baseline.
Zero eligible exposure means unmeasured, even if synthetic tests pass. Unknown
or missing observations stay unknown. Keep a candidate provisional, accept it
within observed scope, revise it, or withdraw it. If the agreed budget is exhausted
or overhead has no observed benefit, withdraw/simplify rather than silently
extending the trial. Any justified extension needs a new bounded checkpoint.
Verify rollback on withdrawal and retain negative evidence. Finish by updating
the established result owner and, when useful, sourcing an observation, conditional
lesson and tested procedure into the existing memory system. Use supersession or
retraction for memory corrections; do not erase the original trial.
If another owner must admit a reviewed ledger record, hand off the exact prepared,
source-pinned proposal and its base/identity, or a reasoned deferral. Preserve the
original preparation error; do not invent evidence to satisfy validation. A
narrative recommendation alone is not a publication-ready proposal.
