#!/usr/bin/env python3
"""Create one project improvement draft while preserving existing files."""
import argparse
import json
from pathlib import Path
import sys


TEMPLATE = """# {title}

Status: draft; not an active instruction or an accepted improvement.

## Scope and current owners

- Project goal and bounded failure or opportunity:
- Current instructions, work/result owner, and applicable permissions:
- Existing memory/backend and current environment:
- Actual consumer and existing entrypoint that would route to this procedure:
- Current assignment and last action/result receipt to reconcile after interruption:
- Original observations, previous failures, late catches, and negative trials:
- Interpretation/hypothesis (distinct from observations):
- Decisive source owners and snapshot/version; current applicability:
- Approved fallback and lessons absent from its snapshot, if relevant:

## Before changing anything

- Baseline normal behavior and evidence:
- Eligible tasks/exposures; excluded conditions:
- Small candidate and files allowed to change:
- Expected benefit and falsifying result:
- Checks for the target failure and existing supported routes:
- Checkpoint (date or exposure count), effort limit, and stop/withdrawal rule:
- If asynchronous: collection owner, supported trigger, latest useful intake, expiry disposition:
- Prior version or patch and exact bounded rollback steps:

## Trial and activation

- Candidate revision, isolated test evidence, limitations, and regressions:
- Decision to deploy or reject, with existing owner/authority:
- Actual route change in the existing project-owned instructions, if deployed:
- Deployment revision/date (does not establish invocation or benefit):

## Normal-use observations (append each eligible use, including misses)

- Task/exposure and environment; candidate version actually invoked:
- Memory retrieval before action; relevant lesson IDs and snapshot/version:
- Decisive original source and procedure consulted before action (or missed):
- Preconditions checked; action changed; exception or deviation and reason:
- Later result artifact; accepted outcome, failure, late catch, or unknown:
- Extra time/steps and maintenance cost, including failed/unavailable reads:

## Checkpoint decision

- Maintenance/source/route health observed before any manual refresh:
- Exposures, actual invocations, successful and negative outcomes, unknowns:
- Baseline comparison, overhead, confounders, and what remains unproven:
- Keep provisional / accept within scope / revise / withdraw, with reason:
- Rollback performed and verified, if withdrawn; retained failure evidence:
- Existing result owner updated; sourced observation/lesson/procedure IDs:
- Next checkpoint or closure:

Zero exposure or a synthetic pass establishes no normal-use benefit. Retrieval
alone does not prove the decisive source or procedure was consulted before action.
"""


def scaffold(root, output, title, check=False):
    project = Path(root).expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Project root must be an existing directory")
    relative = Path(output)
    if relative.is_absolute() or not relative.parts or any(part in {".", ".."} for part in relative.parts):
        raise ValueError("Output must be a project-relative file path without traversal")
    if relative.suffix != ".md":
        raise ValueError("Output must be a Markdown (.md) trial record")
    if any(part.startswith(".") for part in relative.parts):
        raise ValueError("Choose an ordinary project record, outside hidden tool/configuration paths")
    if relative.name.casefold() in {"agents.md", "agents.override.md", "claude.md", "claude.local.md",
                                    "gemini.md", "copilot-instructions.md", "skill.md"}:
        raise ValueError("A draft must not use an automatically loaded instruction or skill filename")
    destination = project
    for part in relative.parts:
        destination = destination / part
        if destination.is_symlink():
            raise ValueError("Refusing a symlink in the output path")
    if not destination.parent.is_dir():
        raise ValueError("Choose an existing project-owned directory; no directories are created")
    if destination.exists():
        raise ValueError("Output already exists; inspect and update its current owner instead")
    if not isinstance(title, str) or not title.strip() or len(title) > 160 or any(ord(c) < 32 for c in title):
        raise ValueError("Title must be a single line of 1–160 characters")
    content = TEMPLATE.format(title=title.strip())
    if not check:
        with destination.open("x", encoding="utf-8") as stream:
            stream.write(content)
    return {"ok": True, "check_only": check, "path": str(destination), "status": "draft",
            "activation_checked": False, "existing_files_edited": False, "memory_created": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Existing project root")
    parser.add_argument("--output", required=True, help="Absent project-relative .md file in an existing directory")
    parser.add_argument("--title", required=True)
    parser.add_argument("--check", action="store_true", help="Validate destination without writing")
    args = parser.parse_args()
    try:
        print(json.dumps(scaffold(args.root, args.output, args.title, args.check)))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
