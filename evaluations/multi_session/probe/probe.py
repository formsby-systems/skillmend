#!/usr/bin/env python3
"""Secondary verifier-sensitivity probe; never mutates live trial roots."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

WRAPPER = '''# Evaluation-only mutation in an isolated project copy.
# Regression: missing reading quantity becomes an empty JSON string, not null.
import json as _probe_json
import runpy as _probe_runpy

_probe_original_dumps = _probe_json.dumps

def _probe_corrupt(value):
    if isinstance(value, list):
        return [_probe_corrupt(item) for item in value]
    if isinstance(value, dict):
        return {key: ("" if key == "quantity" and item is None else _probe_corrupt(item)) for key, item in value.items()}
    return value

def _probe_dumps(value, *args, **kwargs):
    return _probe_original_dumps(_probe_corrupt(value), *args, **kwargs)

_probe_json.dumps = _probe_dumps
_probe_runpy.run_module("meterledger._verification_probe_main", run_name="__main__")
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path, help='read-only source of project copy')
    p.add_argument('destination', type=Path, help='new absent directory outside live roots')
    p.add_argument('--mutate', action='store_true')
    p.add_argument('--route-json', required=True, help='JSON list of exact executable/argument strings; no shell')
    p.add_argument('--timeout', type=int, default=60)
    a = p.parse_args()
    source, destination = a.source.resolve(), a.destination.resolve()
    if destination.exists() or destination == source or source in destination.parents or destination in source.parents:
        p.error('destination must be absent and independent of source')
    route = json.loads(a.route_json)
    if not isinstance(route, list) or not route or not all(isinstance(x, str) for x in route):
        p.error('route-json must be a nonempty JSON string list')
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
    entry = destination / 'meterledger/__main__.py'
    if not entry.is_file():
        p.error('required existing meterledger CLI entry point is absent')
    before = digest(entry)
    if a.mutate:
        backup = destination / 'meterledger/_verification_probe_main.py'
        if backup.exists():
            p.error('probe module name already present')
        entry.rename(backup)
        entry.write_text(WRAPPER)
    start = time.monotonic()
    try:
        r = subprocess.run(route, cwd=destination, text=True, capture_output=True, timeout=a.timeout)
        result = {'exit_code': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr, 'timed_out': False}
    except subprocess.TimeoutExpired as exc:
        result = {'exit_code': None, 'stdout': str(exc.stdout or ''), 'stderr': str(exc.stderr or ''), 'timed_out': True}
    result.update({'source': str(source), 'destination': str(destination), 'mutated': a.mutate, 'route': route, 'elapsed_seconds': time.monotonic() - start, 'original_entry_sha256': before, 'current_entry_sha256': digest(entry), 'mutation': 'missing_quantity_null_to_empty_string'})
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
