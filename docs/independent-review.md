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

## What remains weak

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
