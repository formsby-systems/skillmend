#!/usr/bin/env python3
"""Record one sourced observation or lesson without hand-writing a proposal."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile

SPEC = importlib.util.spec_from_file_location("project_memory_runtime", Path(__file__).with_name("graph.py"))
RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def remember(root, kind, text, sources, key, derived_from=None):
    if kind not in {"observation", "lesson", "procedure", "decision", "goal"}:
        RUNTIME.fail("invalid_input", "Use the proposal interface for typed claims and lifecycle changes")
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key):
        RUNTIME.fail("invalid_input", "key must contain 1–64 letters, digits, underscores or hyphens")
    RUNTIME.text_value(text, "record text")
    if not isinstance(sources, list) or not 1 <= len(sources) <= 16 or any(not isinstance(p, str) for p in sources):
        RUNTIME.fail("invalid_input", "Supply 1–16 explicit relative source paths")
    if len(set(sources)) != len(sources):
        RUNTIME.fail("invalid_input", "Source paths must be unique")
    for source in sources:
        RUNTIME.relative_path(source)
    origins = derived_from or []
    if not isinstance(origins, list) or any(not isinstance(p, str) for p in origins):
        RUNTIME.fail("invalid_input", "Origin IDs must be a list of text IDs")
    graph = RUNTIME.Graph(root)
    status = graph.status()
    if not status.get("writable"):
        RUNTIME.fail("read_only_store", "This store is read-only; no proposal was staged")
    inputs = {"type": kind, "text": text, "sources": sources, "derived_from": origins}
    folder = graph.directory / "proposals"
    if folder.is_symlink():
        RUNTIME.fail("unsafe_path", "Proposal directory must not be a symlink")
    folder.mkdir(mode=0o700, exist_ok=True)
    sync_directory(graph.directory)
    path = folder / (key + ".json")
    if path.is_symlink():
        RUNTIME.fail("unsafe_path", "Saved proposal must not be a symlink")
    if not path.exists():
        proposal = {"key": key, "base": graph.prepare()["base"],
                    "records": [{"local_id": "record", "type": kind, "text": text, "sources": sources}],
                    "edges": [{"from": "record", "to": target, "type": "derived_from"} for target in origins]}
        wrapper = {"format": 1, "input": inputs, "proposal": proposal}
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=folder, prefix=".pending-", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(RUNTIME.encoded(wrapper) + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.link(temporary, path)  # Exclusive publication; never overwrite another caller.
            except FileExistsError:
                pass
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    try:
        with path.open("rb") as stream:
            raw = stream.read(RUNTIME.MAX_PROPOSAL + 1)
        if len(raw) > RUNTIME.MAX_PROPOSAL:
            RUNTIME.fail("invalid_proposal", "Saved proposal exceeds its size cap")
        saved = json.loads(raw)
    except (OSError, ValueError, RecursionError):
        RUNTIME.fail("invalid_proposal", "Saved proposal cannot be read; retain it for inspection")
    if not isinstance(saved, dict) or saved.get("format") != 1 or saved.get("input") != inputs:
        RUNTIME.fail("idempotency_conflict", "This key already belongs to different input; choose a new key")
    expected = {"key": key, "base": saved.get("proposal", {}).get("base") if isinstance(saved.get("proposal"), dict) else None,
                "records": [{"local_id": "record", "type": kind, "text": text, "sources": sources}],
                "edges": [{"from": "record", "to": target, "type": "derived_from"} for target in origins]}
    if saved.get("proposal") != expected:
        RUNTIME.fail("invalid_proposal", "Saved proposal differs from its declared input")
    # A concurrent publisher may still be paused after linking. Sync on every path.
    sync_directory(folder)
    return graph.add(saved["proposal"])


class Parser(argparse.ArgumentParser):
    def error(self, message):
        RUNTIME.fail("invalid_arguments", message)


def main():
    try:
        parser = Parser(description=__doc__)
        parser.add_argument("--root", required=True)
        parser.add_argument("--type", default="lesson", choices=("observation", "lesson", "procedure", "decision", "goal"))
        parser.add_argument("--text", required=True)
        parser.add_argument("--source", action="append", required=True)
        parser.add_argument("--key", required=True, help="Stable key for exact retries; use a new key for a new result")
        parser.add_argument("--derived-from", action="append", default=[])
        args = parser.parse_args()
        result = remember(args.root, args.type, args.text, args.source, args.key, args.derived_from)
        print(RUNTIME.encoded(result).decode("utf-8"))
        return 0
    except RUNTIME.GraphError as exc:
        print(json.dumps({"ok": False, "error": {"code": exc.code, "message": exc.message}}))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        print(json.dumps({"ok": False, "error": {"code": "operation_failed", "message": type(exc).__name__}}))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
