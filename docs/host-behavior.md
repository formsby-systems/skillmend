# Codex and Claude Code: expected behavior

This is a documentation-based compatibility assessment. Codex also has the
[live checks](host-validation.md); authenticated Claude execution is deferred.
The expectation is that both can load this skill, with local Python/file access.
It does not predict identical decisions or compliance across models.

Both support `SKILL.md` with `name`/`description`, optional scripts and references,
and metadata-first loading. This bundle uses common fields and ordinary Markdown,
with references loaded when needed. Those choices support expected portability.
[Codex skills](https://learn.chatgpt.com/docs/build-skills),
[Claude skills](https://code.claude.com/docs/en/skills).

| Behavior | Codex | Claude Code |
| --- | --- | --- |
| Project location | `.agents/skills/project-memory` | `.claude/skills/project-memory` |
| Explicit invocation | `$project-memory` | `/project-memory` |
| Implicit selection | Description-based; large catalogs can omit entries | Description-based; catalog budgets can remove descriptions |
| Same-name skills | Not merged; duplicates can appear | Enterprise/personal/project precedence can select a different copy |

Inspect the effective skill path and keep the short route in the project's
existing instruction owner. A copied folder alone proves neither invocation nor
usefulness. The table follows the hosts' documented discovery contracts.
[Codex discovery](https://learn.chatgpt.com/docs/build-skills),
[Claude discovery](https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name).

Claude reattaches invoked skills after compaction within limits; older entries
can be dropped. Keep the core short and read the decisive procedure again when
needed. This package uses no Claude-only fork, hook or tool-permission fields;
host configuration remains with the project. Its OpenAI UI metadata supplements
the common skill, which carries the actual workflow.
[Claude skill lifecycle](https://code.claude.com/docs/en/skills#skill-content-lifecycle),
[Codex metadata](https://learn.chatgpt.com/docs/build-skills#optional-metadata).

Claude's native auto memory already preserves project learnings. Keep it as an
existing owner when suitable. The graph adds selected original captures and
current-byte checks; it does not make native notes obsolete. Auto memory and
instruction files are context, with loading limits; a saved note cannot enforce
a check. [Claude memory](https://code.claude.com/docs/en/memory).

For a future Claude print-mode trial, ordinary `claude -p` and `--bare` differ:
bare mode changes discovery and authentication. Use the intended normal loading
path, declared tool permissions and saved synthetic project. Check actual skill
and source reads in the trace before accepting activation. Do not infer a pass
from format validation. [Claude programmatic use](https://code.claude.com/docs/en/headless).

The resulting inference is modest: this provider-neutral bundle is expected to
be readable and usable by Claude Code. Exact routing, tool execution, long-session
retention and useful outcomes remain the saved live test's questions.
