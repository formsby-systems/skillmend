#!/usr/bin/env python3
"""Small, local, explicitly sourced project memory. Python 3.10+, standard library."""
from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import sys
import time
import uuid

VERSION = "0.1.0a1"
SCHEMA = 1
MAX_SOURCE = 1024 * 1024
MAX_CAPTURE_TOTAL = 8 * 1024 * 1024
MAX_PACKET = 65536
MAX_QUERY = 4096
MAX_PROPOSAL = 1024 * 1024
ZERO_HASH = "0" * 64
TYPES = {"goal", "decision", "observation", "claim", "lesson", "procedure"}
EDGE_TYPES = {"supports", "contradicts", "depends_on", "derived_from", "applies_to"}


class GraphError(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message
        super().__init__(message)


def require_platform():
    if os.name != "posix" or not all(hasattr(os, name) for name in ("O_NOFOLLOW", "O_DIRECTORY", "O_NONBLOCK")):
        fail("unsupported_platform", "This alpha supports POSIX systems (Linux and macOS) only")


def reject_credentials(data):
    # Deliberately conservative, bounded screening; this cannot recognize every secret.
    patterns = (
        rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----",
        rb"(?i)(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd|client[_-]?secret)[\"']?\s*[:=]\s*[\"']?[^\s\"',;}]{8,}",
        rb"\bAKIA[A-Z0-9]{16}\b",
        rb"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
        rb"\bsk-[A-Za-z0-9_-]{20,}\b",
    )
    if any(re.search(pattern, data) for pattern in patterns):
        fail("credential_content", "Source contains a credential-like pattern; capture refused")


def fail(code, message):
    raise GraphError(code, message)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def text_value(value, name, maximum=8192):
    if not isinstance(value, str) or not value.strip() or len(value.encode("utf-8")) > maximum:
        fail("invalid_input", f"{name} must be nonempty text of at most {maximum} UTF-8 bytes")
    return value


def relative_path(value):
    text_value(value, "path", 1024)
    p = PurePosixPath(value)
    if p.is_absolute() or "\\" in value or value != p.as_posix() or any(x in {"", ".", ".."} for x in value.split("/")):
        fail("unsafe_path", "Only normalized relative paths are accepted")
    for component in p.parts:
        name = component.lower()
        if (name in {".git", ".project-memory", ".ssh", ".aws", ".gnupg", "id_rsa", "id_ed25519"}
                or name.startswith(".env") or any(x in name for x in ("credential", "secret", "private_key", "private-key"))
                or name.endswith((".pem", ".key", ".p12", ".pfx"))):
            fail("unsafe_path", "Credential, secret, and internal paths are excluded")
    return value


def packet_limit(value):
    if type(value) is not int or not 256 <= value <= MAX_PACKET:
        fail("invalid_input", f"max_bytes must be between 256 and {MAX_PACKET}")
    return value


def bounded(result, max_bytes, field="records"):
    packet_limit(max_bytes)
    rows = result[field]
    result[field] = []
    result["truncated"] = False
    for row in rows:
        result[field].append(row)
        if len(encoded(result)) + 1 > max_bytes:
            result[field].pop()
            result["truncated"] = True
            break
    if len(encoded(result)) + 1 > max_bytes:
        fail("packet_too_small", "Metadata does not fit the requested packet cap")
    return result


class Graph:
    """Each public operation validates the on-disk identity and full event chain."""

    def __init__(self, root):
        require_platform()
        self.root = Path(root).expanduser().absolute()
        # Do not silently resolve a copied checkout or a symlink into the writer.
        self.directory = self.root / ".project-memory"
        self.profile_path = self.directory / "project.json"
        self.db_path = self.directory / "graph.sqlite3"

    @classmethod
    def init(cls, root, goal, allow):
        graph = cls(root)
        text_value(goal, "goal")
        if not graph.root.is_dir() or graph.root.resolve() != graph.root:
            fail("invalid_root", "root must be an existing canonical absolute directory")
        if not isinstance(allow, list) or not allow:
            fail("invalid_input", "At least one approved relative source root is required")
        allow = sorted(set(relative_path(p) for p in allow))
        for entry in allow:
            path = graph.root / entry
            if not path.is_dir() or any((graph.root / Path(*PurePosixPath(entry).parts[:i])).is_symlink() for i in range(1, len(PurePosixPath(entry).parts) + 1)):
                fail("unsafe_path", "Approved source roots must be existing directories without symlinks")
        profile = {"schema": SCHEMA, "project_uuid": str(uuid.uuid4()), "root": str(graph.root),
                   "canonical_root": str(graph.root), "mode": "canonical", "allow": allow, "goal": goal}
        try:
            graph.directory.mkdir(mode=0o700)
        except FileExistsError:
            fail("already_initialized", "Project memory directory already exists")
        try:
            (graph.directory / ".gitignore").write_text("*\n", encoding="utf-8")
            conn = sqlite3.connect(graph.db_path)
            with conn:
                conn.executescript("""
                    CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                    CREATE TABLE events (seq INTEGER PRIMARY KEY, payload TEXT NOT NULL, previous_hash TEXT NOT NULL, hash TEXT NOT NULL);
                    CREATE TABLE sources (id TEXT PRIMARY KEY, event INTEGER NOT NULL REFERENCES events(seq), path TEXT NOT NULL, bytes BLOB NOT NULL, hash TEXT NOT NULL);
                    CREATE TABLE receipts (key TEXT PRIMARY KEY, payload_hash TEXT NOT NULL, result TEXT NOT NULL);
                """)
                for key, value in profile.items():
                    conn.execute("INSERT INTO metadata VALUES (?,?)", (key, json.dumps(value)))
            conn.close()
            os.chmod(graph.db_path, 0o600)
            with graph.profile_path.open("x", encoding="utf-8") as stream:
                json.dump(profile, stream, indent=2, sort_keys=True)
                stream.write("\n")
            os.chmod(graph.profile_path, 0o600)
        except BaseException:
            # Leave evidence for manual recovery rather than removing an unknown directory.
            raise
        return {"ok": True, "project_uuid": profile["project_uuid"], "root": str(graph.root), "base": graph.prepare()["base"]}

    def _profile(self):
        if self.root.resolve() != self.root or self.directory.is_symlink() or self.profile_path.is_symlink() or self.db_path.is_symlink():
            fail("identity_mismatch", "Project root and memory files must not be symlinks")
        try:
            profile = json.loads(self.profile_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            fail("invalid_profile", "Cannot read project identity profile")
        if not isinstance(profile, dict) or profile.get("schema") != SCHEMA or profile.get("root") != str(self.root):
            fail("identity_mismatch", "Profile does not bind this root")
        if profile.get("mode") not in {"canonical", "snapshot"}:
            fail("invalid_profile", "Unknown project mode")
        if profile["mode"] == "canonical" and profile.get("canonical_root") != str(self.root):
            fail("identity_mismatch", "Only the canonical project root may write")
        return profile

    def _validate(self, conn, profile):
        try:
            meta = {key: json.loads(value) for key, value in conn.execute("SELECT key,value FROM metadata")}
        except (sqlite3.Error, ValueError):
            fail("invalid_store", "Not a project-memory store")
        expected = {k: profile.get(k) for k in ("schema", "project_uuid", "canonical_root", "allow", "goal")}
        if any(meta.get(k) != v for k, v in expected.items()) or meta.get("root") != profile["canonical_root"] or meta.get("mode") != "canonical":
            fail("identity_mismatch", "Store identity does not match project profile")
        previous, count = ZERO_HASH, 0
        for seq, payload, prev, actual in conn.execute("SELECT seq,payload,previous_hash,hash FROM events ORDER BY seq"):
            count += 1
            if seq != count or prev != previous or actual != digest(previous.encode() + payload.encode("utf-8")):
                fail("integrity_error", "Event prefix is not intact")
            previous = actual
        if profile["mode"] == "snapshot" and profile.get("watermark") != {"event_count": count, "prefix_hash": previous}:
            fail("integrity_error", "Snapshot watermark differs from its sealed prefix")
        # Source bytes are part of the event commitment; validate without touching source files.
        committed = {}
        for (payload,) in conn.execute("SELECT payload FROM events ORDER BY seq"):
            event = json.loads(payload)
            for source in event.get("captured_sources", []):
                committed[source["id"]] = source
        seen = set()
        for sid, event, path, data, sha in conn.execute("SELECT id,event,path,bytes,hash FROM sources"):
            wanted = committed.get(sid)
            if wanted != {"id": sid, "event": event, "path": path, "hash": sha} or digest(data) != sha:
                fail("integrity_error", "Retained source differs from its event commitment")
            seen.add(sid)
        if seen != set(committed):
            fail("integrity_error", "Retained source is missing")
        return {"project_uuid": profile["project_uuid"], "event_count": count, "prefix_hash": previous}

    @contextlib.contextmanager
    def _connect(self, write=False):
        profile = self._profile()
        if write and profile["mode"] != "canonical":
            fail("read_only_snapshot", "Restored snapshots are historical and cannot write")
        if not self.db_path.is_file():
            fail("invalid_store", "Project store is missing")
        conn = sqlite3.connect(self.db_path.as_uri() + ("?mode=rw" if write else "?mode=ro"), uri=True, timeout=10)
        try:
            conn.execute("PRAGMA foreign_keys=ON")
            if write:
                conn.execute("BEGIN IMMEDIATE")
            else:
                conn.execute("BEGIN")
            base = self._validate(conn, profile)
            yield conn, profile, base
            if write:
                conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def prepare(self):
        with self._connect() as (_, profile, base):
            return {"ok": True, "base": base, "mode": profile["mode"]}

    def status(self):
        with self._connect() as (_, profile, base):
            return {"ok": True, "base": base, "mode": profile["mode"], "goal": profile["goal"], "allow": profile["allow"]}

    def _approved(self, path, profile):
        relative_path(path)
        if not any(path.startswith(root + "/") for root in profile["allow"]):
            fail("unapproved_source", "Source is outside approved roots")

    def _read_file(self, path, profile):
        """Open every path component relative to a pinned descriptor, refusing symlinks."""
        self._approved(path, profile)
        parts = PurePosixPath(path).parts
        import stat
        flags = os.O_RDONLY | os.O_NOFOLLOW
        descriptors = []
        try:
            parent = os.open(self.root, flags | os.O_DIRECTORY)
            descriptors.append(parent)
            for part in parts[:-1]:
                parent = os.open(part, flags | os.O_DIRECTORY, dir_fd=parent)
                descriptors.append(parent)
            fd = os.open(parts[-1], flags | os.O_NONBLOCK, dir_fd=parent)
            descriptors.append(fd)
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode):
                fail("unsafe_path", "Source must be a regular file")
            if before.st_size > MAX_SOURCE:
                fail("source_too_large", f"Whole source exceeds {MAX_SOURCE} bytes")
            chunks, length = [], 0
            while True:
                chunk = os.read(fd, min(65536, MAX_SOURCE + 1 - length))
                if not chunk:
                    break
                chunks.append(chunk)
                length += len(chunk)
                if length > MAX_SOURCE:
                    fail("source_too_large", "Whole source exceeds the capture cap")
            after = os.fstat(fd)
            if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                fail("source_changed_during_read", "Source changed during capture")
            data = b"".join(chunks)
            try:
                data.decode("utf-8")
            except UnicodeDecodeError:
                fail("invalid_encoding", "Only whole UTF-8 sources can be captured")
            reject_credentials(data)
            return data
        except FileNotFoundError:
            fail("source_missing", "Source does not exist")
        except OSError as exc:
            fail("source_unavailable", f"Source cannot be safely opened (errno {exc.errno})")
        finally:
            for fd in reversed(descriptors):
                os.close(fd)

    def _cutoff(self, asof, base):
        if asof is None:
            return base["event_count"]
        if type(asof) is not int or not 0 <= asof <= base["event_count"]:
            fail("invalid_asof", "asof must be an existing event prefix count")
        return asof

    def _view(self, conn, cutoff):
        records, edges, consults = {}, [], {}
        for seq, raw in conn.execute("SELECT seq,payload FROM events WHERE seq<=? ORDER BY seq", (cutoff,)):
            event = json.loads(raw)
            if event["kind"] == "add":
                for record in event["records"]:
                    records[record["id"]] = {**record, "event": seq, "lifecycle": "active"}
                edges.extend(event["edges"])
                for change in event["changes"]:
                    records[change["target"]]["lifecycle"] = "retracted" if change["action"] == "retract" else "superseded"
                    records[change["target"]]["lifecycle_event"] = seq
                    if change["action"] == "supersede":
                        records[change["target"]]["replacement"] = change["replacement"]
            elif event["kind"] == "consult":
                consults[event["id"]] = event
            elif event["kind"] == "use":
                record = event["record"]
                records[record["id"]] = {**record, "event": seq, "lifecycle": "active"}
        return records, edges, consults

    def _freshness(self, conn, record, profile, cache):
        if not record["sources"]:
            return {"state": "unsourced", "owners": []}
        owners = []
        for sid in record["sources"]:
            path, original = conn.execute("SELECT path,hash FROM sources WHERE id=?", (sid,)).fetchone()
            if profile["mode"] == "snapshot":
                state = "historical_only"
            else:
                if path not in cache:
                    try:
                        cache[path] = ("read", digest(self._read_file(path, profile)))
                    except GraphError as exc:
                        cache[path] = ("missing" if exc.code == "source_missing" else "unavailable", None)
                state, actual = cache[path]
                if state == "read":
                    state = "unchanged" if actual == original else "changed"
            owners.append({"source_id": sid, "path": path, "state": state})
        states = {owner["state"] for owner in owners}
        overall = next((x for x in ("historical_only", "unavailable", "missing", "changed") if x in states), "unchanged")
        return {"state": overall, "owners": owners}

    def _decorate(self, conn, records, profile):
        cache = {}
        for record in records.values():
            record["freshness"] = self._freshness(conn, record, profile, cache)
            if record["type"] == "lesson":
                record["reuse"] = "recheck_preconditions" if record["freshness"]["state"] == "unchanged" else "historical_recheck_required"
        groups = {}
        for record in records.values():
            if "claim" in record:
                claim = record["claim"]
                group = groups.setdefault((claim["key"], claim["scope"]), set())
                if record["lifecycle"] == "active" and record["freshness"]["state"] == "unchanged":
                    group.add(claim["polarity"])
        for record in records.values():
            if "claim" in record:
                claim = record["claim"]
                signs = groups[(claim["key"], claim["scope"])]
                record["claim_status"] = "conflict" if len(signs) == 2 else "supported" if "+" in signs else "refuted" if "-" in signs else "unknown"
                record["claim_status_basis"] = "active_assertions_with_unchanged_sources;not_proof_or_authorization"
        return records

    def _query(self, conn, profile, base, query, limit, max_bytes, asof=None):
        if not isinstance(query, str) or len(query.encode("utf-8")) > MAX_QUERY:
            fail("query_too_large", f"query must be text of at most {MAX_QUERY} UTF-8 bytes")
        if type(limit) is not int or not 1 <= limit <= 100:
            fail("invalid_input", "limit must be between 1 and 100")
        packet_limit(max_bytes)
        cutoff = self._cutoff(asof, base)
        records, _, _ = self._view(conn, cutoff)
        records = self._decorate(conn, records, profile)
        terms = sorted(set(re.findall(r"\w+", query.casefold())))
        scored = []
        for record in records.values():
            haystack = (record["text"] + " " + encoded(record.get("claim", {})).decode()).casefold()
            exact = query == record["id"]
            score = sum(term in haystack for term in terms)
            if exact or not query or (terms and score == len(terms)):
                scored.append((0 if exact else 1, -score, record["event"], record["id"], record))
        scored.sort(key=lambda item: item[:-1])
        result = bounded({"ok": True, "asof": cutoff, "records": [item[-1] for item in scored[:limit]], "truncated": False}, max_bytes)
        result["truncated"] = result["truncated"] or len(scored) > limit
        return result

    def query(self, query="", limit=20, max_bytes=8192, asof=None):
        with self._connect() as (conn, profile, base):
            return self._query(conn, profile, base, query, limit, max_bytes, asof)

    def explain(self, record_id, max_bytes=8192, asof=None):
        packet_limit(max_bytes)
        with self._connect() as (conn, profile, base):
            cutoff = self._cutoff(asof, base)
            records, edges, consults = self._view(conn, cutoff)
            if record_id in consults:
                result = {"ok": True, "asof": cutoff, "consult": consults[record_id]}
                if len(encoded(result)) + 1 > max_bytes:
                    fail("packet_too_small", "Consultation does not fit the packet cap")
                return result
            if record_id not in records:
                fail("not_found", "Record does not exist at this prefix")
            records = self._decorate(conn, records, profile)
            related = [edge for edge in edges if record_id in (edge["from"], edge["to"])]
            # One atomic explanation; never present a cropped record as complete.
            result = {"ok": True, "asof": cutoff, "record": records[record_id], "edges": related}
            if len(encoded(result)) + 1 > max_bytes:
                fail("packet_too_small", "Explanation does not fit the packet cap")
            return result

    def source(self, source_id, max_bytes=8192, asof=None):
        packet_limit(max_bytes)
        with self._connect() as (conn, _, base):
            cutoff = self._cutoff(asof, base)
            row = conn.execute("SELECT event,path,bytes,hash FROM sources WHERE id=? AND event<=?", (source_id, cutoff)).fetchone()
            if row is None:
                fail("not_found", "Source does not exist at this prefix")
            event, path, data, sha = row
            result = {"ok": True, "id": source_id, "event": event, "path": path, "hash": sha,
                      "encoding": "base64", "bytes": base64.b64encode(data).decode("ascii"), "historical": True}
            if len(encoded(result)) + 1 > max_bytes:
                fail("packet_too_small", "Whole source does not fit the packet cap; use source_bytes API")
            return result

    def source_bytes(self, source_id, asof=None):
        """Retained bytes API, still identity-checked. Up to MAX_SOURCE bytes."""
        with self._connect() as (conn, _, base):
            cutoff = self._cutoff(asof, base)
            row = conn.execute("SELECT bytes FROM sources WHERE id=? AND event<=?", (source_id, cutoff)).fetchone()
            if row is None:
                fail("not_found", "Source does not exist at this prefix")
            return row[0]

    def _append(self, conn, base, event, captured, key, payload_hash, result):
        seq = base["event_count"] + 1
        event["captured_sources"] = [{"id": sid, "event": seq, "path": path, "hash": digest(data)} for sid, path, data in captured]
        raw = encoded(event).decode("utf-8")
        sha = digest(base["prefix_hash"].encode() + raw.encode("utf-8"))
        conn.execute("INSERT INTO events VALUES (?,?,?,?)", (seq, raw, base["prefix_hash"], sha))
        for sid, path, data in captured:
            conn.execute("INSERT INTO sources VALUES (?,?,?,?,?)", (sid, seq, path, data, digest(data)))
        result.update({"ok": True, "event": seq, "base": {"project_uuid": base["project_uuid"], "event_count": seq, "prefix_hash": sha}})
        conn.execute("INSERT INTO receipts VALUES (?,?,?)", (key, payload_hash, encoded(result).decode()))
        return result

    def _replay(self, conn, key, proposal_hash):
        text_value(key, "idempotency key", 256)
        row = conn.execute("SELECT payload_hash,result FROM receipts WHERE key=?", (key,)).fetchone()
        if row:
            if row[0] != proposal_hash:
                fail("idempotency_conflict", "Key already belongs to a different payload")
            return json.loads(row[1])
        return None

    def _base(self, proposed, actual):
        if not isinstance(proposed, dict):
            fail("invalid_input", "Write base must be a JSON object")
        if proposed != actual:
            fail("stale_base", "Proposal must pin this project UUID and the entire current event prefix")

    def add(self, proposal):
        if not isinstance(proposal, dict) or len(encoded(proposal)) > MAX_PROPOSAL:
            fail("invalid_input", "Proposal must be a bounded JSON object")
        if set(proposal) - {"key", "base", "records", "edges", "changes"}:
            fail("invalid_input", "Unknown proposal fields")
        hashed = digest(encoded({"operation": "add", "proposal": proposal}))
        with self._connect(write=True) as (conn, profile, base):
            replay = self._replay(conn, proposal.get("key"), hashed)
            if replay is not None:
                return replay
            self._base(proposal.get("base"), base)
            incoming, edges, changes = proposal.get("records", []), proposal.get("edges", []), proposal.get("changes", [])
            if not all(isinstance(x, list) and len(x) <= 100 for x in (incoming, edges, changes)) or not (incoming or edges or changes):
                fail("invalid_input", "Proposal requires 1–100 records, edges, or lifecycle changes per list")
            current, _, _ = self._view(conn, base["event_count"])
            seq, captured, local_ids, records = base["event_count"] + 1, [], {}, []
            captured_size = 0
            for index, incoming_record in enumerate(incoming, 1):
                if not isinstance(incoming_record, dict) or set(incoming_record) - {"local_id", "type", "text", "sources", "claim"}:
                    fail("invalid_input", "Unknown record fields")
                kind = incoming_record.get("type")
                if kind not in TYPES:
                    fail("invalid_input", "Unsupported record type")
                local = incoming_record.get("local_id", str(index))
                if not isinstance(local, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", local) or local in local_ids:
                    fail("invalid_input", "local_id must be unique and contain 1–64 letters, digits, underscores, or hyphens")
                rid = f"n:{seq}:{index}"
                local_ids[local] = rid
                record = {"id": rid, "type": kind, "text": text_value(incoming_record.get("text"), "record text"), "sources": []}
                paths = incoming_record.get("sources", [])
                if not isinstance(paths, list) or not 1 <= len(paths) <= 16 or len(paths) != len(set(paths)):
                    fail("invalid_input", "Each record must cite 1–16 unique whole source paths")
                for path in paths:
                    data = self._read_file(path, profile)
                    captured_size += len(data)
                    if captured_size > MAX_CAPTURE_TOTAL:
                        fail("capture_too_large", "A write may capture at most 8 MiB of whole sources")
                    sid = f"s:{seq}:{len(captured) + 1}"
                    captured.append((sid, path, data))
                    record["sources"].append(sid)
                if kind == "claim":
                    claim = incoming_record.get("claim")
                    if not isinstance(claim, dict) or set(claim) != {"key", "scope", "polarity"} or claim["polarity"] not in {"+", "-"}:
                        fail("invalid_input", "Claim requires exactly key, scope, and + or - polarity")
                    text_value(claim["key"], "claim key", 256)
                    text_value(claim["scope"], "claim scope", 1024)
                    record["claim"] = claim
                elif "claim" in incoming_record:
                    fail("invalid_input", "Only claim records may have claim fields")
                records.append(record)
            known = set(current) | {r["id"] for r in records}
            def resolve(value):
                if not isinstance(value, str):
                    fail("invalid_input", "Node reference must be text")
                rid = local_ids.get(value, value)
                if rid not in known:
                    fail("unknown_reference", "Referenced node does not exist")
                return rid
            resolved_edges = []
            for edge in edges:
                if not isinstance(edge, dict) or set(edge) != {"from", "to", "type"} or edge["type"] not in EDGE_TYPES:
                    fail("invalid_input", "Edge must have from, to, and a supported type")
                resolved_edges.append({"from": resolve(edge["from"]), "to": resolve(edge["to"]), "type": edge["type"]})
            resolved_changes, changed = [], set()
            for change in changes:
                if not isinstance(change, dict) or change.get("action") not in {"retract", "supersede"}:
                    fail("invalid_input", "Lifecycle action must be retract or supersede")
                keys = {"action", "target"} | ({"replacement"} if change["action"] == "supersede" else set())
                if set(change) != keys:
                    fail("invalid_input", "Incorrect lifecycle change fields")
                target = resolve(change["target"])
                if target not in current or current[target]["lifecycle"] != "active" or target in changed:
                    fail("invalid_lifecycle", "Only an existing active node can change lifecycle once")
                changed.add(target)
                result = {"action": change["action"], "target": target}
                if change["action"] == "supersede":
                    replacement = resolve(change["replacement"])
                    if replacement == target or replacement in changed or (replacement in current and current[replacement]["lifecycle"] != "active"):
                        fail("invalid_lifecycle", "Replacement must be a distinct active node")
                    result["replacement"] = replacement
                resolved_changes.append(result)
            event = {"kind": "add", "records": records, "edges": resolved_edges, "changes": resolved_changes, "time_ns": time.time_ns()}
            return self._append(conn, base, event, captured, proposal["key"], hashed,
                                {"record_ids": local_ids, "records": [r["id"] for r in records]})

    def consult(self, query, lessons, task, outcome, key, base, max_bytes=8192):
        """Persist the exact retrieval used before an independently captured outcome."""
        payload = {"query": query, "lessons": lessons, "task": task, "outcome": outcome, "key": key, "base": base, "max_bytes": max_bytes}
        hashed = digest(encoded({"operation": "consult", "payload": payload}))
        with self._connect(write=True) as (conn, profile, actual):
            replay = self._replay(conn, key, hashed)
            if replay is not None:
                return replay
            self._base(base, actual)
            text_value(task, "task")
            self._approved(outcome, profile)
            # The later artifact must be absent at consultation, not a convenient old log.
            try:
                self._read_file(outcome, profile)
            except GraphError as exc:
                if exc.code != "source_missing":
                    raise
            else:
                fail("outcome_exists", "Consultation requires a new, absent outcome artifact path")
            if not isinstance(lessons, list) or not lessons or len(lessons) > 16 or len(set(lessons)) != len(lessons):
                fail("invalid_input", "Consult must name 1–16 unique lesson IDs")
            snapshot = self._query(conn, profile, actual, query, 100, max_bytes)
            results = {record["id"]: record for record in snapshot["records"]}
            if any(rid not in results or results[rid]["type"] != "lesson" or results[rid]["lifecycle"] != "active" for rid in lessons):
                fail("lesson_not_retrieved", "Every selected lesson must appear as an active lesson in the actual bounded retrieval")
            cid = f"c:{actual['event_count'] + 1}"
            event = {"kind": "consult", "id": cid, "nonce": uuid.uuid4().hex, "task": task, "outcome": outcome,
                     "lessons": lessons, "query": query, "snapshot": snapshot, "retrieved_base": actual, "time_ns": time.time_ns()}
            return self._append(conn, actual, event, [], key, hashed,
                                {"consult_id": cid, "nonce": event["nonce"], "snapshot": snapshot, "outcome": outcome})

    def use(self, consult_id, lessons, decision, preconditions, outcome, key, base):
        payload = {"consult_id": consult_id, "lessons": lessons, "decision": decision, "preconditions": preconditions,
                   "outcome": outcome, "key": key, "base": base}
        hashed = digest(encoded({"operation": "use", "payload": payload}))
        with self._connect(write=True) as (conn, profile, actual):
            replay = self._replay(conn, key, hashed)
            if replay is not None:
                return replay
            self._base(base, actual)
            _, _, consults = self._view(conn, actual["event_count"])
            consult = consults.get(consult_id)
            if consult is None:
                fail("unknown_consult", "Consultation does not exist in this project")
            if lessons != consult["lessons"] or outcome != consult["outcome"]:
                fail("use_mismatch", "Use must bind the exact consulted lesson list and reserved outcome path")
            text_value(decision, "decision")
            text_value(preconditions, "preconditions")
            data = self._read_file(outcome, profile)
            try:
                artifact = json.loads(data)
            except (ValueError, UnicodeDecodeError):
                fail("invalid_outcome", "Outcome must be a JSON artifact")
            required = {"consult_id": consult_id, "nonce": consult["nonce"], "lesson_ids": lessons,
                        "decision": decision, "preconditions": preconditions}
            if not isinstance(artifact, dict) or any(artifact.get(k) != v for k, v in required.items()):
                fail("invalid_outcome", "Outcome must bind consult_id, nonce, lesson_ids, decision, and preconditions")
            text_value(artifact.get("result"), "outcome result")
            # A consultation can establish only one observed use; exact idempotent replay is above.
            for (raw,) in conn.execute("SELECT payload FROM events"):
                previous = json.loads(raw)
                if previous["kind"] == "use" and previous["record"]["consult_id"] == consult_id:
                    fail("consult_already_used", "Consultation already has an observed use")
            seq = actual["event_count"] + 1
            sid, rid = f"s:{seq}:1", f"n:{seq}:1"
            record = {"id": rid, "type": "use", "text": artifact["result"], "sources": [sid], "consult_id": consult_id,
                      "lesson_ids": lessons, "task": consult["task"], "decision": decision, "preconditions": preconditions,
                      "evidence_limit": "local_artifact_not_authenticated_execution"}
            event = {"kind": "use", "record": record, "time_ns": time.time_ns()}
            return self._append(conn, actual, event, [(sid, outcome, data)], key, hashed, {"records": [rid]})

    def backup(self, target):
        target = Path(target).expanduser().absolute()
        with self._connect() as (conn, profile, _):
            if profile["mode"] != "canonical":
                fail("read_only_snapshot", "Back up the canonical store, not an existing snapshot")
            try:
                target.mkdir(mode=0o700)
            except FileExistsError:
                fail("target_exists", "Backup target must be a new directory")
            (target / ".gitignore").write_text("*\n", encoding="utf-8")
            destination = sqlite3.connect(target / "graph.sqlite3")
            try:
                conn.backup(destination)
                copied = self._validate(destination, profile)
                integrity = destination.execute("PRAGMA integrity_check").fetchone()[0]
                if integrity != "ok":
                    fail("integrity_error", "Backup failed SQLite integrity check")
            finally:
                destination.close()
            code = Path(__file__).read_bytes()
            (target / "graph.py").write_bytes(code)
            manifest = {"format": SCHEMA, "version": VERSION, "code_hash": digest(code),
                        "profile": profile, "watermark": {"event_count": copied["event_count"], "prefix_hash": copied["prefix_hash"]},
                        "database_hash": digest((target / "graph.sqlite3").read_bytes())}
            (target / "manifest.json").write_bytes(encoded(manifest) + b"\n")
            return {"ok": True, "target": str(target), "watermark": manifest["watermark"]}

    @classmethod
    def restore(cls, root, backup, destination):
        """Original source root may be absent; the archived profile supplies its identity."""
        require_platform()
        backup, target = Path(backup).expanduser().absolute(), Path(destination).expanduser().absolute()
        expected_root = str(Path(root).expanduser().absolute())
        if backup.is_symlink() or (backup / "manifest.json").is_symlink() or (backup / "graph.sqlite3").is_symlink():
            fail("unsafe_path", "Backup files must not be symlinks")
        try:
            manifest = json.loads((backup / "manifest.json").read_bytes())
            if not isinstance(manifest, dict) or not isinstance(manifest.get("profile"), dict):
                fail("invalid_backup", "Backup manifest and its profile must be JSON objects")
            profile = manifest["profile"]
        except (OSError, ValueError, KeyError, TypeError):
            fail("invalid_backup", "Backup manifest is missing or malformed")
        if manifest.get("format") != SCHEMA or profile.get("root") != expected_root or profile.get("canonical_root") != expected_root or profile.get("mode") != "canonical":
            fail("identity_mismatch", "Archived profile does not bind the explicitly supplied original root")
        if (backup / "graph.py").is_symlink() or digest((backup / "graph.py").read_bytes()) != manifest.get("code_hash"):
            fail("integrity_error", "Archived runtime hash does not match its manifest")
        local_profile = Path(expected_root) / ".project-memory/project.json"
        if local_profile.exists():
            with cls(root)._connect() as (_, live_profile, _):
                if live_profile["project_uuid"] != profile.get("project_uuid"):
                    fail("identity_mismatch", "Existing root belongs to a different project than this backup")
        if digest((backup / "graph.sqlite3").read_bytes()) != manifest.get("database_hash"):
            fail("integrity_error", "Backup database hash does not match its manifest")
        graph = cls(root)
        source = sqlite3.connect((backup / "graph.sqlite3").as_uri() + "?mode=ro", uri=True)
        try:
            copied = graph._validate(source, profile)
            watermark = {"event_count": copied["event_count"], "prefix_hash": copied["prefix_hash"]}
            if watermark != manifest.get("watermark") or source.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                fail("integrity_error", "Backup watermark or SQLite integrity check failed")
            if target.resolve() != target:
                fail("unsafe_path", "Restore destination must be canonical; no destination was created")
            try:
                target.mkdir(mode=0o700)
            except FileExistsError:
                fail("target_exists", "Restore destination must be a new isolated directory")
            directory = target / ".project-memory"
            directory.mkdir(mode=0o700)
            (directory / ".gitignore").write_text("*\n", encoding="utf-8")
            dest = sqlite3.connect(directory / "graph.sqlite3")
            try:
                source.backup(dest)
            finally:
                dest.close()
            restored = {**profile, "root": str(target), "mode": "snapshot", "watermark": watermark}
            (directory / "project.json").write_bytes(encoded(restored) + b"\n")
        finally:
            source.close()
        return {"ok": True, "root": str(target), "mode": "snapshot", "base": cls(target).prepare()["base"]}


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        fail("invalid_arguments", message)


def parser():
    p = JsonArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, help="Explicit canonical project root; original root for restore")
    commands = p.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("--goal", required=True)
    init.add_argument("--allow", action="append", required=True)
    commands.add_parser("status")
    commands.add_parser("prepare")
    add = commands.add_parser("add")
    add.add_argument("--proposal", required=True, help="JSON file, or - for standard input")
    query = commands.add_parser("query")
    query.add_argument("--query", default="")
    query.add_argument("--limit", type=int, default=20)
    for name in ("explain", "source"):
        command = commands.add_parser(name)
        command.add_argument("--id", required=True)
    for command in (query, commands.choices["explain"], commands.choices["source"]):
        command.add_argument("--asof", type=int)
        command.add_argument("--max-bytes", type=int, default=8192)
    consult = commands.add_parser("consult")
    consult.add_argument("--query", required=True)
    consult.add_argument("--task", required=True)
    consult.add_argument("--max-bytes", type=int, default=8192)
    use = commands.add_parser("use")
    use.add_argument("--consult", required=True)
    use.add_argument("--decision", required=True)
    use.add_argument("--preconditions", required=True)
    for command in (consult, use):
        command.add_argument("--lesson", action="append", required=True)
        command.add_argument("--outcome", required=True)
        command.add_argument("--key", required=True)
        command.add_argument("--base", required=True, help="JSON file containing prepare output or its base field")
    backup = commands.add_parser("backup")
    backup.add_argument("--target", required=True)
    restore = commands.add_parser("restore")
    restore.add_argument("--backup", required=True)
    restore.add_argument("--destination", required=True)
    return p


def read_json(path):
    if path == "-":
        data = sys.stdin.buffer.read(MAX_PROPOSAL + 1)
    else:
        with open(path, "rb") as stream:
            data = stream.read(MAX_PROPOSAL + 1)
    if len(data) > MAX_PROPOSAL:
        fail("invalid_input", "JSON input exceeds size cap")
    try:
        return json.loads(data)
    except ValueError:
        fail("invalid_input", "Input is not valid JSON")


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        graph = Graph(args.root)
        cmd = args.command
        if cmd == "init":
            result = Graph.init(args.root, args.goal, args.allow)
        elif cmd in {"prepare", "status"}:
            result = getattr(graph, cmd)()
        elif cmd == "add":
            result = graph.add(read_json(args.proposal))
        elif cmd == "query":
            result = graph.query(args.query, args.limit, args.max_bytes, args.asof)
        elif cmd in {"source", "explain"}:
            result = getattr(graph, cmd)(args.id, args.max_bytes, args.asof)
        elif cmd in {"consult", "use"}:
            base = read_json(args.base)
            if not isinstance(base, dict):
                fail("invalid_input", "Write base input must be a JSON object")
            base = base.get("base", base)
            if not isinstance(base, dict):
                fail("invalid_input", "Write base field must be a JSON object")
            common = {"lessons": args.lesson, "outcome": args.outcome, "key": args.key, "base": base}
            if cmd == "consult":
                result = graph.consult(args.query, task=args.task, max_bytes=args.max_bytes, **common)
            else:
                result = graph.use(args.consult, decision=args.decision, preconditions=args.preconditions, **common)
        elif cmd == "backup":
            result = graph.backup(args.target)
        else:
            result = Graph.restore(args.root, args.backup, args.destination)
        sys.stdout.buffer.write(encoded(result) + b"\n")
        return 0
    except GraphError as exc:
        result = {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError) as exc:
        result = {"ok": False, "error": {"code": "operation_failed", "message": type(exc).__name__}}
    sys.stdout.buffer.write(encoded(result) + b"\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
