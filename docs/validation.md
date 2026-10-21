# Alpha validation

Version: `0.1.0a2`. These are software and workflow checks on synthetic projects,
not a benchmark demonstrating productivity or permanent mistake prevention.

The follow-up [independent review](independent-review.md) includes a real receipt
integrity defect found after the first release checks, its repair, the candid
usability verdict, competing alternatives and remaining false-positive retrieval.
The current suite has 44 tests. Fixed synthetic recall cases improved from 3/20
to 19/20 intended active lessons in the first five rows, with 8/8 zero-overlap
negatives empty. Follow-up overlapping-topic challenges still retrieve unrelated
records; inspect the complete evaluation rather than treating that score as a
general semantic-retrieval benchmark.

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

The first local test environment is macOS with Python 3.14.5. GitHub Actions runs
the suite and demo on the declared Linux/macOS matrix; inspect the actual Checks
results for a particular revision. A configured matrix is not evidence of a pass.
Fresh Claude Code activation, other hosts, WSL, large-scale workloads, hard I/O
deadlines, semantic source sufficiency, malicious same-user resistance and causal
productivity benefits have not been established.

All shipped examples were authored as synthetic examples. Source and Git history
are reviewed for private material; secret-pattern scanning supplements that review.
Those checks cannot prove the absence of every possible secret. There is no
telemetry or automatic collection of user trials. See [evaluation](evaluation.md)
for how to report meaningful future evidence.
