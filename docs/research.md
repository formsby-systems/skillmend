# Research and design choices

This package is an original, deliberately small implementation. These primary
sources inform the design; their experiments have not been reproduced here and
their reported gains are not results for this skill. Versions below are explicit.

| Source | What it contributes and what it does not establish |
| --- | --- |
| [VibeMemBench v1](https://arxiv.org/html/2609.23570v1) | Evaluates executable coding outcomes under matched conditions. Most tested memory/solver combinations did not beat their baselines. Task screening and injection choices constrain transfer. Memory retrieval needs downstream evaluation. |
| [MemTrace v1](https://arxiv.org/html/2610.04838v1) | Links execution history to repository state and checks validity during continuation. Its multi-component system motivates source and state binding; results cannot be transferred to this smaller runtime. |
| [Reflexion v4](https://arxiv.org/abs/2303.11366v4) | Uses textual feedback across trials without changing model weights. Reflections need evaluation and do not become true through repetition. |
| [Voyager v2](https://arxiv.org/abs/2305.16291v2) | Retains executable procedures with environmental feedback. Minecraft results do not establish coding benefits; its use of “skills” differs from the packaging format used here. |
| [LongMemEval v1](https://arxiv.org/abs/2410.10813v1) | Separates retrieval, temporal updates and abstention in conversation memory. Useful test categories; conversation QA is not completed project work. |
| [PROV-O](https://www.w3.org/TR/prov-o/) | Distinguishes entities, activities and provenance. Provenance alone establishes neither truth nor action authority. The runtime is not a PROV-O implementation. |
| [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/) | Metadata does not automatically weaken an asserted axiom. This runtime uses explicit claim/lifecycle views instead of asserting every stored report as a fact. It implements no OWL reasoning. |
| [SQLite isolation](https://sqlite.org/isolation.html) and [online backup](https://sqlite.org/backup.html) | Support a local transactional ledger and consistent copies. Correct proposal validation, source binding and restoration still require application behavior. |

## Existing approaches

The [MCP memory server](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)
already provides persistent entities, observations and relationships through MCP.
[Graphiti](https://github.com/getzep/graphiti) offers temporal graph infrastructure
and richer retrieval with additional service/model configuration. This package
focuses on a small local deployment and an evidence-aware project workflow. It
does not claim a new category or comparable capability at a smaller size.

Native agent memory and concise checkpoints can be sufficient for small tasks.
For example, [Claude Code memory](https://code.claude.com/docs/en/memory) already
supports project instructions and auto-memory. Add this package when explicit
source history, relationships, correction and project isolation solve a real need.

## Packaging sources

The [Agent Skills specification](https://agentskills.io/specification) defines the
shared folder format. [Codex documentation](https://learn.chatgpt.com/docs/build-skills)
and [Claude Code documentation](https://code.claude.com/docs/en/skills) define their
own discovery and invocation behavior. A shared format does not make hooks,
permissions or skill selection identical. See [compatibility](compatibility.md).

The design choices above are engineering interpretations, not requirements imposed
by these papers. [Evaluate the workflow](evaluation.md) against the simpler
baseline before adding services, embeddings, automatic extraction or inference.
