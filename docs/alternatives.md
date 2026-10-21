# Alternatives and fit

Project memory is an established category. SQLite, portable skills and “no API
key” do not establish uniqueness. This comparison was inspected on 20 October
2026 using public repositories and selected implementation paths. Competing
products were not installed or benchmarked end to end.

| Alternative | Where it overlaps or is a better fit |
| --- | --- |
| [MCP memory server](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) | Persistent entities, observations and relationships through MCP. Useful when a common tool interface matters; its graph operations do not supply this package's source-byte commitments. |
| [MCP Memory Service](https://github.com/doobidoo/mcp-memory-service) | Richer retrieval, consolidation and host integrations, including a documented Codex adapter. More infrastructure, substantially more automatic behavior. |
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Automatic observations, summaries, retrieval and a visible viewer. Stronger capture ergonomics and distribution; summarization and deployment have additional dependencies. |
| [Beads](https://github.com/gastownhall/beads) | Persistent tasks, dependency graphs, ready-work discovery and synchronization. Better aligned with work ownership and multiple agents; this skill should complement that role. |
| [skillmem](https://github.com/liza-studio/skillmem) | Very close overlap: local SQLite, Claude/Codex, learning/provenance and chained history. Its inspected freshness mechanism is time based; current source-byte comparison and consultation bindings are a narrower distinction here. |
| [Graph Memory Starter](https://github.com/Glitch-Cat-Club/graph-memory-starter) | Lightweight SQLite graph and prompt integration with source-document pointers and recursive retrieval. The inspected recall path does not re-read current source bytes. |
| [Second-brain-audit](https://github.com/coleam00/skills/tree/main/.claude/skills/second-brain-audit) | A portable workflow already audits stale claims against newer evidence without requiring another store. Source freshness is not a new problem discovered by this package. |
| [Graphify](https://github.com/Graphify-Labs/graphify) | A broad, queryable graph over code and documents, with multi-host skill installation. Its corpus mapping and extraction scope differ from this small, explicitly authored evidence ledger. |

Our positioning hypothesis is narrower: **recover the earlier decision, inspect
its original evidence, and see which source owners changed before relying on it.**
The standard-library runtime and committed evidence history may be useful for
that workflow. This is a combination observed among the inspected alternatives,
not proof that no equivalent tool exists.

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
