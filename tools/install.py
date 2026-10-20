#!/usr/bin/env python3
"""Copy the self-contained skill; never edit host settings or project memory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys


def install(agent, project=None, user=False, check=False):
    source = Path(__file__).resolve().parents[1] / "skills" / "project-memory"
    base = Path.home() if user else Path(project).expanduser().resolve()
    if not base.is_dir():
        raise ValueError("The installation root must be an existing directory")
    agents = ("codex", "claude") if agent == "both" else (agent,)
    folders = {"codex": ".agents", "claude": ".claude"}
    destinations = []
    for name in agents:
        destination = base / folders[name] / "skills" / "project-memory"
        for parent in (destination.parent.parent, destination.parent):
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError("Refusing an installation through a symlink or non-directory")
        if destination.exists() or destination.is_symlink():
            raise ValueError("Skill already exists; retain it for rollback before installing a new version")
        destinations.append(destination)
    files = sorted(p for p in source.rglob("*") if p.is_file())
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("The skill bundle must not contain symlinks")
    if not (source / "SKILL.md").is_file() or not (source / "scripts" / "graph.py").is_file():
        raise ValueError("Incomplete skill bundle")
    manifest = {str(p.relative_to(source)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in files if "__pycache__" not in p.parts and p.suffix != ".pyc"}
    created = []
    try:
        if not check:
            for destination in destinations:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.mkdir()  # Exclusive creation: never overwrite another installation.
                created.append(destination)
                for relative in manifest:
                    target = destination / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source / relative, target)
                (destination / ".installation.json").write_text(
                    json.dumps({"format": 1, "files": manifest}, indent=2) + "\n", encoding="utf-8")
    except BaseException:
        for destination in created:
            shutil.rmtree(destination)
        raise
    return {"ok": True, "check_only": check, "destinations": [str(p) for p in destinations],
            "files_per_skill": len(manifest), "instructions_edited": False,
            "next": "Invoke $project-memory in Codex or /project-memory in Claude Code."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=("codex", "claude", "both"))
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", help="Existing project directory")
    scope.add_argument("--user", action="store_true", help="Install for the current OS user")
    parser.add_argument("--check", action="store_true", help="Show the plan without writing")
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.agent, args.project, args.user, args.check), ensure_ascii=True))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
