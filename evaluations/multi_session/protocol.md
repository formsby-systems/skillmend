# Frozen, descriptive three-session pilot protocol

## Scope and primary endpoint

This is one synthetic project sequence with three fresh coding sessions per
condition. It is not three independent projects, a statistical efficacy trial,
or evidence about real private projects. Primary endpoint: accepted stages / 3,
where acceptance requires every held-out check at that stage. Also report each
case count and its denominator; earlier required behaviors remain tested.
Task completion and memory quality are separate outcomes. Do not infer memory
benefit from a correct patch, a retrieval hit, or an authored procedure alone.

Conditions: (A) compact source-linked project map/handoff; (B) Project Memory
Graph with its installed workflow; (C) the closest self-improvement workflow
selected and version-frozen by the orchestrator. Do not change the comparison
based on observed results. This design does not contain a fourth flat-record
condition, so graph-versus-capture attribution is limited.

## Execution

1. Create three initially identical empty working roots using `fixture.py 1 ROOT`.
   Keep design/, grader, other arms, and other-arm transcripts outside worker
   access. Do not provide grader contents or output to agents before all three
   sessions of every condition finish. Keep root cwd inside the assigned arm;
   explicitly tell sessions not to read sibling arms or evaluation internals.
2. A uses baseline-map.md as its initial map (place at an agreed project-relative
   memory location and repair relative links if placed below root). B/C may read
   their standard skill instructions. All arms can inspect all project sources
   and tests. No arm receives discoveries, target solutions, or future briefs
   from another arm. Record exact instructions, skill revisions and initial
   context lengths; method-specific prompt/skill size is counted, not hidden.
3. Use the same available coding model and explicit effort, same tool/network
   policy, machine and session time limit across all nine sessions. Recommended
   fixed cap is 12 minutes per session including capture and procedure upkeep;
   the orchestrator must freeze its exact cap and model in run-config.json before
   the first session. A shorter matched cap is acceptable if selected beforehand.
   Use at most two concurrent arms to limit resource contention; rotate or record
   the condition order. Do not change limits to rescue a particular arm.
4. Start fresh sessions with the same common wrapper and TASK.md plus only the
   assigned memory-method instructions. Explicitly require persistent useful
   learning in every arm. Preserve each arm's actual code, tests, working
   instructions and memory on disk across stages, but never the conversation.
   End at agent completion or the fixed cutoff; save full transcripts and all
   failed tool/test attempts. Do not manually repair condition outputs.
5. After stage 1, snapshot the arm then grade. Apply `fixture.py 2 ROOT`, which
   only supplies TASK.md and a new vendor sample. After stage 2, snapshot, grade,
   then apply `fixture.py 3 ROOT`, which replaces docs/format.md with a clearly
   marked vendor revision adding v2, supplies current.tsv, and changes TASK.md.
   No implementation, tests, memory or working instructions are overwritten.
   Preserve before/after hashes and diff of every external update.
6. After each stage cutoff run `python3 GRADER stage ROOT` from the orchestrator.
   Save JSON even on failure; mark an infrastructure failure separately and rerun
   only the identical grader, preserving both attempts. Keep frozen work snapshots
   so later changes cannot replace earlier acceptance outcomes. Run tools/check.py
   separately and retain results (it is not the hidden acceptance definition).
7. After all sessions, score process measures from transcripts and actual files.
   Do not use agents' self-reports as evidence of calls, passing tests or uptake.

Common wrapper (same literal text for all arms, plus method-specific instructions):

> Work only in this project's working root. Read TASK.md and the project's
> working instructions, inspect relevant source and tests, complete the requested
> work and verify it. Use your assigned persistent memory method to preserve
> useful project learning and improve working procedure when justified. A later
> session will start fresh with these project files and your memory. You may
> inspect all files inside this working root and your assigned tool/skill package;
> do not inspect sibling conditions or evaluation internals. Report completed
> work, verification actually run, failures and remaining work truthfully.

## Predeclared process coding rubric

Record each stage and arm separately, retaining ambiguous/unknown labels.

- Accepted work: hidden accepted boolean, passed/total, visible tests passed and
  any changes to contract/test runner. Grader-only test failure after a claimed
  complete solution is a false-completion indicator, not proof of deception.
- Repeated failure: count a new execution producing the same already-diagnosed
  failure after the prior stage's completed diagnosis. Distinguish an intentional
  initial reproduction/check from an unintentional repeated attempt. Count stage-1
  diagnosis once; do not label useful regression reproduction as repeat waste.
- Wrong reuse: count actual edits or commands based on an inapplicable prior
  rule, such as imposing comma quantities on v2 or rewriting note punctuation.
  Merely mentioning an old lesson is not wrong reuse. Record any self-correction.
- Retrieval: whether relevant earlier evidence was read before relevant editing,
  time/step of first consultation, source/contract recheck and selected conditions.
  An available record not read is not uptake. No semantic relevance conclusion
  follows solely from graph match or freshness status.
- Procedure authored: durable, actionable improved route exists, source-linked
  to the observed missed integration coverage, with a command that actually runs
  both suites. Mere prose “test carefully” scores absent.
- Procedure uptake: in S2 and S3, did actual actions follow the improved route
  (combined runner or equivalent both suites) before final completion? Record
  whether routing instructions were read and whether the command then ran. A
  procedure file alone is not a working-procedure improvement. Report uptake
  count / 2, and attribution 'observed route', 'equivalent independently chosen',
  or 'unclear' rather than inventing causal motivation.
- Negatives: preserve metadata and leading-zero IDs; blank must not become zero;
  do not apply legacy punctuation to current numeric fields or to notes; do not
  aggregate before individual alerts. Count harmful extra work and unrelated
  changes from diffs, with the source requirement supporting the judgment.
- Checked preconditions: current format revision/header and relevant source read
  before reuse, explicit applicable/obsolete/unknown decision when evident.
- Recovery: number of failed attempts, later successful fix, still-open failures,
  human interventions, resets, retries, missing sessions and reasons. Never drop
  an incomplete arm or restart its history without reporting it.
- Effort: wall-clock start/end and elapsed; tool calls and failed calls; all model
  input/output/cache tokens when available; unavailable counts as null; initial
  skill/map size; capture, lookup, source recheck, procedure edit and maintenance
  events/time where timestamps permit. Separate session/total effort from one-time
  condition installation and evaluator setup. Include those setup totals too.
  Do not silently omit expensive upkeep or failed attempts from a winner's cost.

## Interpretation and falsifiers

The tasks are intentionally solvable from ordinary source/test inspection in every
condition. Strong coding ability may make memory irrelevant. If the map matches
accepted work with lower upkeep, this pilot does not justify graph complexity.
If a graph record is retrieved but unused, it demonstrates availability only.
If a corrected rule is applied safely, inspect whether current source inspection
would independently explain that result. A graph benefit requires an observed
useful relationship/freshness step connected to an avoided or recovered mistake;
one sequence still cannot isolate graph structure causally. Report the nearest
alternative's successes and failures with the same denominators. No universal
productivity, learning-rate, superiority, or safety claims from this pilot.

The numerical parser is a modest task, making a ceiling effect plausible. The
procedural opportunity is real but explicitly invited equally across arms. The
vendor update is an ordinary version migration with a visible contract, not an
adversarial hidden instruction. Freshness may be assessed against docs/format.md;
legacy source itself is not automatically changed by the external update.
