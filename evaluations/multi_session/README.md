# Fresh-session project-learning pilot

One synthetic project, three stages per method. Original outcomes are frozen;
these are now known fixtures, not a new held-out benchmark. See
[the full interpretation](../../docs/multi-session-comparison.md) and
[results.json](results.json). No private project data or third-party skill code
is included. The baseline map is a template whose relative links resolve when
copied to the generated project root. Raw host transcripts remain private because they contain local
execution metadata; the checked-in results are sanitized derived summaries.

Inputs were frozen before runs. `inputs.json` records copied input hashes and
original manifest hashes. `protocol.md` is unchanged; its recommended cap was
superseded by the pre-run configuration's matched **360 seconds**. Model:
`gpt-6-astra`, Medium. Two concurrent arms maximum. Actual code/tests/procedures
and memory persisted across fresh conversations. No grader feedback or manual
repairs reached agents.

To repeat (requires your own agent account):

1. Prepare separate absent project directories with `python3 fixture.py 1 ROOT`.
   Put `baseline-map.md` at the map arm's root as `PROJECT_MAP.md`. Install the
   ledger/alternative package only in its assigned arm; use pinned historical
   versions for an original-version replication. Keep evaluators and other arms
   outside agent access, and explicitly forbid reading them.
2. Give each fresh session the same task and the common protocol wrapper, plus
   its assigned memory method. In the original ledger arm the bundled ledger
   was explicitly assigned. The upstream arm explicitly invoked self-improvement
   and self-healing, with their full portable runtime bundles but no hooks.
3. Save each agent's finished working tree, transcript, elapsed time and failures.
   Grade the saved tree with `python3 grader.py 1 SNAPSHOT`; do not show results
   to the worker. Apply `python3 fixture.py 2 ROOT`, start a new conversation and
   repeat; then use stage 3. Never reset the agent's code to a reference solution.
4. Inspect trace order, actual normal-route use, current-source checks and upkeep;
   artifact existence is insufficient. Grade CLI string/null types separately:
   the frozen grader's Decimal conversions do not assert every JSON type.

The upstream condition used [pskoett/pskoett-ai-skills](https://github.com/pskoett/pskoett-ai-skills/tree/47dc16a191d10c35a9c71203a65bb00752c79f94)
at `47dc16a191d10c35a9c71203a65bb00752c79f94`; see the comparison for scope and
activation caveats. Download/inspect it separately under its license. This is not
an automatic installer or a bundled copy of that project.

The [secondary probe](probe/protocol.md) was frozen before final results. On
separate copies of each final snapshot, compare the initial unit-only route and
actual final normal route, with and without the selected mutation:

```sh
python3 probe/probe.py SNAPSHOT NEW_COPY --route-json '["python3","tools/check.py"]' --mutate
```

Also run each unmodified control and the original quick route
`["python3","-m","unittest","discover","-s","tests","-v"]`. Inspect
`python3 -m meterledger show data/operations.csv` in the mutated copy to confirm
missing quantities became empty strings. No live project is changed. This probe
measures selected detection sensitivity, not graph value or ordinary recurrence.

`candidate-results.json` records the later map-first regression retake. It is
separate from the original comparison and must not replace it.
