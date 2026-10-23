# Does memory help the work?

The runnable demo and tests establish software behavior on synthetic cases.
They do not establish that users finish work faster or make fewer mistakes.
No cross-agent productivity benchmark is claimed for this package.

The [frozen three-method pilot](multi-session-comparison.md) found equal accepted
work and observed later route use, with lower session effort for the map. It does
not demonstrate a graph advantage. Synthetic fixtures and the original negative
result are retained.

Use [the skill's learning guide](../skills/project-memory/references/learning.md)
for the decision cycle. For a project trial, choose task sequences and the primary
outcome before seeing which condition wins:

| Condition | Purpose |
| --- | --- |
| Existing compact handoff and source search | Practical baseline |
| Same evidence as flat structured records | Value of capture alone |
| Same evidence and typed relationships with freshness checks | Added value of this workflow |

Keep the agent, tools, source access, task cutoff, environment and effort budget
matched. Reuse sealed snapshots for each condition. Do not seed memory with a
target solution or a later discovery. Repeated seeds within one task are not
independent tasks.

Record accepted completions, regressions, repeated failure conditions, false
completion, missed/late retrieval, checked preconditions, justified exceptions,
human correction, recovery and total effort. Include capture, review, storage,
lookup, maintenance and failed attempts. Retain denominators, missing outcomes
and contrary evidence. A small pilot supports descriptive findings; it is not
a universal performance estimate.

Make real task constraints visible to workers. Distinguish semantic preservation
from byte identity. If a frozen criterion rejects useful extra validation, retain
that score and explain the mismatch; revise a future protocol prospectively,
rather than rewriting the completed result or adding a task restriction afterward.

For any published case, provide synthetic or explicitly redistributable artifacts,
exact package version, host/model version, baseline, stopping rule and limitations.
Never publish original private project memory as an evaluation fixture.

## Retrieval diagnostics and the abstention tradeoff

Run `python3 evaluations/recall.py`. Successful exit means the diagnostic ran;
individual failed cases remain in its JSON. The original
[`recall_cases.json`](../evaluations/recall_cases.json) and historical
[`results.json`](../evaluations/results.json) are unchanged.
[`retrieval_results.json`](../evaluations/retrieval_results.json) records both
runtimes, their hashes, every returned result and every miss from this follow-up.

Retrieval requires two distinct normalized query terms in one record when the
query contains two or more terms. A one-term query can match one term. Exact node
IDs and empty-query browsing remain available. Terms from separate records are
not combined to pass the gate. This conservative rule reduces accidental
one-word matches; it also rejects some relevant natural-language questions.

Direct matches rank by matched-term count, then the sum of reciprocal record
frequencies for those terms, then active lifecycle, event and ID. A replacement
stays beside its matched superseded record so competing matches do not bury the
correction. Other one-hop authored neighbors follow the matches and corrections.
`retrieval.role` distinguishes `match`, `context` and `browse`;
`matched_terms` reports actual overlap even for context. `required_terms` states
the direct-match threshold. Context carries its originating `via` ID and relation;
an edge does not establish relevance, agreement, source support or applicability.
Context can still be explicitly selected in a consultation if it is an active
lesson or procedure present in the actual bounded packet. Consultation continues to retain
that packet and does not upgrade its context to an independently matched result.

`insufficient_overlap` reports weak lexical matches that did not seed retrieval.
The corresponding omission count excludes records included as attached context.
`zero_overlap`, result-limit and byte-cap omissions remain separate. An empty
result is not a completeness claim. After a miss, inspect a distinctive keyword,
an already known exact ID or a bounded browse, and check the original source and
conditions before selecting a lesson. Single-word discovery remains ambiguous.

| Synthetic diagnostic | Previous any-overlap rule | Conservative rule |
| --- | ---: | ---: |
| Original expected lesson in first five results | 19/20 | 15/20 |
| Original unrelated queries returning nothing | 8/8 | 8/8 |
| Four previously observed lexical traps returning nothing | 0/4 | 4/4 |
| Independent-agent mixed-topic expected record in first five | 7/8 | 6/8 |
| Independent-agent mixed-topic unrelated queries returning nothing | 0/4 | 2/4 |

The original set's additional misses concern comma-separated imports, backup
during writes, restoring a project store, and recovering a deleted owner's file.
Its memoizer/tenant paraphrase was already missed. The independently authored
set additionally misses a portrait-resizing paraphrase; both versions miss its
JavaScript-deployment paraphrase. Two unrelated held-out questions still return
records because `inventory balance` overlaps a transaction lesson and `customer
account` overlaps a CSV lesson. Two matching terms are not semantic evidence.

The mixed-topic [fixture](../evaluations/heldout_retrieval.json) was authored by a
separate agent without the candidate rule or outcomes, frozen before either
runtime was run, and used unchanged. Its SHA-256 is
`fe1ee94c835ddf54d689f66d5f18e98067ea62e6192e88fc11cd4180c7bf1ed7`.
It covers ten topics with eight positive and four negative queries. These are
editorial judgments from agents, not human demand or an external benchmark.
The conservative default is a precision-versus-recall choice; these small sets
do not establish a net utility gain, semantic understanding or productivity.
