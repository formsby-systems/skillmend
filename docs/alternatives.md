# Alternatives and fit

Project memory is an established category. SQLite, portable skills and “no API
key” do not establish uniqueness. This comparison was inspected on 20 October
2026 using public repositories and selected implementation paths. A follow-up
[matched agent pilot](multi-session-comparison.md) ran the upstream learning pair
and a compact map; skillmem received a separate local CLI mechanism check. Other
products were inspected, not benchmarked end to end.

| Alternative | Where it overlaps or is a better fit |
| --- | --- |
| [MCP memory server](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) | Persistent entities, observations and relationships through MCP. Useful when a common tool interface matters; its graph operations do not supply this package's source-byte commitments. |
| [MCP Memory Service](https://github.com/doobidoo/mcp-memory-service) | Richer retrieval, consolidation and host integrations, including a documented Codex adapter. More infrastructure, substantially more automatic behavior. |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Automatic observations, summaries, retrieval and a visible viewer. Stronger capture ergonomics and distribution; summarization and deployment have additional dependencies. |
| [Beads](https://github.com/gastownhall/beads) | Persistent tasks, dependency graphs, ready-work discovery and synchronization. Better aligned with work ownership and multiple agents; this skill should complement that role. |
| [skillmem](https://github.com/liza-studio/skillmem) | Very close overlap: local SQLite, Claude/Codex, learning/provenance and chained history. Its inspected freshness mechanism is time based; current source-byte comparison and consultation bindings are a narrower distinction here. |
| [Graph Memory Starter](https://github.com/Glitch-Cat-Club/graph-memory-starter) | Lightweight SQLite graph and prompt integration with source-document pointers and recursive retrieval. The inspected recall path does not re-read current source bytes. |
| [Second-brain-audit](https://github.com/coleam00/skills/tree/main/.claude/skills/second-brain-audit) | A portable workflow already audits stale claims against newer evidence without requiring another store. Source freshness is not a new problem discovered by this package. |
| [Graphify](https://github.com/Graphify-Labs/graphify) | A broad, queryable code/document graph with incremental changed-file rebuilds, watch/staleness handling, multi-host installation and Obsidian export. Its corpus mapping scope differs from this explicitly authored evidence ledger; changed-source detection is already available there. |
| [Obsidian](https://obsidian.md/help/cli) | Local Markdown notes, links, backlinks and graph navigation, plus an official CLI for scripting. A project map can live in an existing vault. This package does not replace that human interface or establish easier onboarding. |
| [Self-improvement / self-healing skills](https://github.com/pskoett/pskoett-ai-skills/tree/47dc16a191d10c35a9c71203a65bb00752c79f94/skills/self-improvement) | Close workflow overlap: verified fix handoffs, recurring-pattern promotion into project instructions or skills, and context maintenance with authority, invalidation triggers and revalidation. Generic learning-to-skill promotion is already available. |
| [Browser Harness](https://github.com/browser-use/browser-harness) | An execution harness that creates reusable helpers while doing browser work, with a protected core and editable workspace. Better aligned with autonomous browser execution; a different operational scope from this evidence ledger. |
| [project-lessons](https://github.com/IvanYang007/project-lessons/tree/dcdfb95ab31a46b2d2e2aaeac394b9920b63e3e9) | An adjacent coding-agent skill producing evidence-linked project guidance from Git history, with incremental refresh and contradiction retirement. Its inspected scripts mine recurrence signals and validate output structure; these are distinct from current-byte source checks and consultation-bound outcomes. |

Our positioning hypothesis is narrower: **recover the earlier decision, inspect
its original evidence, and see which source owners changed before relying on it.**
The standard-library runtime and committed evidence history may be useful for
that workflow. This is a combination observed among the inspected alternatives,
not proof that no equivalent tool exists.

The improvement route extends that hypothesis to a project-owned procedure:
retain the baseline and contrary evidence, test the real consumer, preserve an
exact rollback, and observe later eligible use. These are workflow instructions;
the scaffold does not enforce acceptance or activate the procedure. Other tools
already teach self-improvement. The distinction to test is whether this package's
evidence and applicability checks make resulting procedures safer to reuse at a
reasonable upkeep cost, rather than whether it can write another skill file.

The niche can also be absorbed by other tools. For example,
[Claude-Mem issue 4943](https://github.com/thedotmack/claude-mem/issues/4943)
proposes relocating code anchors and marking changed code. At inspection this
was a proposal, not a shipped capability. It is one contributor's evidence of
interest, not a market-size estimate.

Choose a compact handoff and native memory when they already work. Choose a
larger service when automatic capture, semantic retrieval, teamwork or remote
storage matter more. Evaluate this skill where stale evidence and reconstruction
regularly cause costly mistakes. No comparative productivity advantage has been
demonstrated.

The follow-up inspection pinned Graphify at
[`b90b9df`](https://github.com/Graphify-Labs/graphify/tree/b90b9df7949bd04a15b40a1624af85d0a9cfdf04).
Its incremental updates and stale-graph handling correct an overly narrow view
of the competing product. Obsidian also supports automation through its documented
CLI. Neither was installed in the matched coding-agent trial; source inspection
does not establish comparative task performance or onboarding speed.

The closest workflow trial used the unchanged
[self-improvement/self-healing pair](https://github.com/pskoett/pskoett-ai-skills/tree/47dc16a191d10c35a9c71203a65bb00752c79f94).
A separate skillmem mechanism check exercised learn, recall, update and history.
Time-based freshness remained fresh after an authored source-policy change; that
matches its inspected contract. This is a limited implementation distinction,
not a head-to-head semantic-retrieval or productivity result.

## What the independent trial actually found

A separate agent chose a URL-path decoder failure, authored and ran a regression
check, then recorded a later use. Original evidence retention, source-change
detection and consultation/outcome bindings worked. Natural paraphrase retrieval
missed a relevant lesson, and a query about an explicit exception returned it.
An omitted dependency was invisible to freshness checking; a harmless comment
also caused `changed`. These are material usability limits even though they
match the documented whole-file and author-selected-source model.

The durable behavioral improvement was the regression check. The graph retained
its evidence; it did not create, invoke or enforce that check. Favor a compact
handoff or an existing memory service when it provides the same useful outcome
with less work. That earlier decoder trial did not compare alternatives; the
later [matched pilot](multi-session-comparison.md) did, and found no graph advantage.
