# Alpha validation

Version: `0.1.0a5`. These are software and workflow checks on synthetic projects,
not a benchmark demonstrating productivity or permanent mistake prevention.

The follow-up [independent review](independent-review.md) includes a real receipt
integrity defect found after the first release checks, its repair, the candid
usability verdict, competing alternatives and remaining false-positive retrieval.
The current suite has 59 tests, including execution from an installed bundle
without the repository layout. The conservative retrieval rule finds 15/20
intended lessons in the original set, with 8/8 unrelated queries empty and all
four known one-word traps rejected. The frozen independent-agent mixed-topic set
finds 6/8 intended records with 2/4 unrelated queries empty. This is a documented
precision/recall tradeoff from the previous 19/20 rule, not a general semantic
retrieval or utility benchmark. Inspect the [complete evaluation](evaluation.md).

- The unit suite covers source retention and freshness, claims/conflicts, lifecycle
  history, exact replay, optimistic concurrency, a process crash during a write,
  foreign project refusal, safe capture, bounded responses, consultation/use
  bindings and isolated recovery.
- The runnable demo executes an initial sorting failure and a correction, retrieves
  the lesson before a later test, records its outcome, flags old evidence as
  changed, and restores a historical backup.
- An independent agent used only the installed skill and an isolated synthetic
  project's original files. It rejected a stale readiness handoff, fixed the actual
  failing acceptance test, passed both checks, recorded a sourced lesson and
  procedure, and recovered their evidence from backup. Memory was initially empty;
  this trial demonstrates initial learning and recovery, not later lesson reuse.
- Independent review found malformed JSON shapes that bypassed structured CLI
  errors. Explicit boundary validation and regression checks repaired them. The
  agent trial found that a noncanonical restore path created an empty directory
  before refusal; preflight now rejects it before writing, permitting a canonical
  retry at the same destination.
- A final privacy probe found that a fresh project without ignore rules could
  accidentally stage its memory. New memory, backup and restored memory directories
  now include local ignore rules, tested against actual Git behavior. This does
  not remove prior tracked data or prevent an explicit forced add.
- The skill passes the skill-creator frontmatter validator. The installer is
  checked for separate host directories, preserved instructions, refusal of
  overwrites and symlink destinations, and dry-run behavior.
- Four real fresh Codex CLI sessions exercised learning, later evidence retrieval,
  a tested project-owned procedure, normal instruction routing, rollback and
  bound procedure reuse. Independent review inspected trace order and reran tests.
  A real invocation exposed the lesson-only consultation gap; the repaired runtime
  accepts retrieved active procedures, preserves aliases/replays, and passed a
  final fresh-host check. See [live host validation](host-validation.md) for exact
  conditions, development-version caveats and the unauthenticated Claude failure.
- The improvement workflow also passed a separate agent-operated forward trial:
  real synthetic decoder failure, preserved-route negative control, scoped fix,
  exact rollback and later ordinary entrypoint. The optional scaffold is not an
  execution harness. It refuses known instruction paths and reports custom host
  activation as unchecked; no new memory store is required by this workflow.

- The [matched fresh-session comparison](multi-session-comparison.md) retained
  all nine original outcomes. Every method passed all stages and used the normal
  check in both later sessions; no graph advantage was observed. The selected
  regression probe confirms better detection from the combined check in all arms.
  The default now starts with the existing map; the ledger is optional. Three
  further fresh sessions passed the same stages using the revised skill and a
  map without creating a ledger. This known-fixture retake is not held-out evidence.

- The README onboarding walkthrough was exercised in two further fresh Codex CLI
  sessions using its actual setup and prompts. Original project files persisted;
  the second prompt did not explicitly invoke the skill. The supplied stages
  passed 15/15 and 20/20 checks without creating a ledger. This is a known-fixture
  onboarding check, not a new effectiveness comparison. Independent review
  confirmed the earlier handoff/current-source reads before edits and adopted
  check use in the second session. The sample has no Git repository; the CLI test
  used its isolated non-Git mode. Both sessions attempted unavailable Git status,
  and one broad source read encountered `__pycache__`. Those tool failures are
  retained; they did not prevent source inspection or the verified repair.

- A controlled slow-source probe exposed a reader holding SQLite against a
  concurrent writer. Query/explain now detach validated prefix metadata before
  source I/O. The new gated regression fails against the earlier runtime and
  passes for both operations after repair: the writer commits a correction while
  the reader remains paused, the reader retains its old prefix, and the next read
  sees the correction. Independent review verified full-prefix corruption refusal,
  changed source bytes and unchanged atomic consultation/replay behavior. This
  removes one lock cause; it adds no hard filesystem timeout or automatic failover.

- Three independently authored, frozen source-recovery cases exercised the
  existing core skill in fresh Codex sessions: already-covered work (3/3 checks),
  a changed requirement (5/5), and valid unrelated work (4/4). Independent trace
  review confirmed original-source/prior-result consultation, appropriate scope,
  no duplicate production implementation and no false blocking. The covered case
  changed no production code. Extra evidence/test artifacts still added upkeep.
  This is one-condition synthetic capability evidence, not an incremental-value
  estimate; no new mandatory core instructions were justified or added.

- Two further frozen fresh-session probes exercised the unchanged skill on a
  stale waiting handoff and a wrong-task delivery. The matching case passed 5/5
  artifact checks. The wrong-task case passed 4/5: it rejected the unrelated
  delivery and completed the requested behavior, but added three relevant test
  assertions where the hidden evaluator required unchanged test bytes. Original
  assertions remained. Preserve the frozen non-acceptance; no agent-visible test
  immutability rule existed, so this does not establish a permission violation.
  Independent traces confirmed source/scope checks and receiving validation.
  These are capability observations, not evidence that new optional guidance
  improves outcomes, captures a timed result, or resumes an idle host.

The first local test environment is macOS with Python 3.14.5. GitHub Actions runs
the suite and demo on the declared Linux/macOS matrix; inspect the actual Checks
results for a particular revision. A configured matrix is not evidence of a pass.
Authenticated Claude Code activation, other hosts, WSL, large-scale workloads, hard I/O
deadlines, semantic source sufficiency, malicious same-user resistance and causal
productivity benefits have not been established.

All shipped examples were authored as synthetic examples. Source and Git history
are reviewed for private material; secret-pattern scanning supplements that review.
Those checks cannot prove the absence of every possible secret. There is no
telemetry or automatic collection of user trials. See [evaluation](evaluation.md)
for how to report meaningful future evidence.
