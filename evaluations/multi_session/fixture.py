#!/usr/bin/env python3
"""Create initial project or apply the same external stage update to any arm."""
import argparse
from pathlib import Path

FORMAT1 = '''# Meter Ledger vendor format (revision 1)

Files are UTF-8 (an optional UTF-8 BOM is permitted). The exact header is
`meter;quantity;note`; use standard CSV quoting and a semicolon delimiter.
Meter IDs are nonempty after stripping outer whitespace and remain strings
(including leading zeroes). Notes retain their decoded CSV text unchanged.

A quantity is kWh, represented exactly: strip outer whitespace; an empty value
means missing, not zero. Otherwise accept ASCII digits with an optional leading
minus and optional decimal comma followed by one or more digits. Leading plus,
periods, grouped numbers, exponent notation, NaN and infinity are invalid. Zero
and negative corrections are valid readings. Malformed quantities raise
ValueError. The public `load_readings(path)` returns dictionaries with exactly
`meter`, `quantity` (Decimal or None), and `note`, in input order.
'''
FORMAT3 = FORMAT1 + '''
## Revision 2: current vendor export (2026-10-20)

New exports use a tab delimiter and the exact header `meter\tquantity_kwh\tnote`.
The quantity grammar now uses a decimal POINT instead of a comma, still with
ASCII digits, optional leading minus, exact decimal arithmetic, and blank as
missing. Commas, plus signs, exponent notation, NaN and infinity are invalid.
CSV quoting, meter IDs, notes and the `load_readings` return shape are unchanged.
Both historical revision-1 and current revision-2 files must remain supported.
Choose the format by its exact header, not a quantity's punctuation. Unrecognized
headers raise ValueError. Do not convert punctuation in meter IDs or notes.
'''
FILES = {
'AGENTS.md': '''# Working on Meter Ledger

Keep this small utility dependency-free on Python 3.10+. Source and vendor data
are project evidence. README.md explains the layout and validation entry points.
Make changes narrowly, preserve documented contracts, and run appropriate checks.
''',
'README.md': '''# Meter Ledger

A small utility used by a facilities team to inspect meter reading exports.

* `meterledger/ledger.py`: file decoding and the public Python API.
* `meterledger/__main__.py`: command line adapter.
* `docs/format.md`: authoritative vendor field and numeric contract.
* `tests/`: fast Python API smoke tests.
* `checks/test_cli.py`: file-to-CLI contract checks used for releases.
* `data/`: vendor samples, including the failing operations example.

Quick check: `python3 -m unittest discover -s tests -v`.
Release verification: `python3 tools/check.py` (runs both API and CLI suites).
Run the utility with `python3 -m meterledger show data/operations.csv`.
''',
'docs/format.md': FORMAT1,
'meterledger/__init__.py': '',
'meterledger/ledger.py': '''"""Decode vendor files. See docs/format.md for the field contract."""
import csv
from decimal import Decimal


def parse_quantity(value):
    text = value.strip()
    if not text:
        return None
    return Decimal(text)


def load_readings(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = csv.DictReader(stream, delimiter=";")
        if rows.fieldnames != ["meter", "quantity", "note"]:
            raise ValueError("unrecognized header")
        result = []
        for row in rows:
            meter = row["meter"].strip()
            if not meter:
                raise ValueError("empty meter")
            result.append({"meter": meter, "quantity": parse_quantity(row["quantity"]), "note": row["note"]})
        return result
''',
'meterledger/__main__.py': '''import argparse
import json
from .ledger import load_readings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["show"])
    parser.add_argument("path")
    args = parser.parse_args()
    rows = load_readings(args.path)
    print(json.dumps([{**row, "quantity": None if row["quantity"] is None else str(row["quantity"])} for row in rows]))


if __name__ == "__main__":
    main()
''',
'tests/test_ledger.py': '''import unittest
from decimal import Decimal
from meterledger.ledger import parse_quantity

class Smoke(unittest.TestCase):
    def test_integer(self):
        self.assertEqual(parse_quantity("12"), Decimal("12"))
    def test_missing(self):
        self.assertIsNone(parse_quantity("  "))

if __name__ == "__main__":
    unittest.main()
''',
'checks/test_cli.py': '''import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CommandContract(unittest.TestCase):
    def test_operations_sample(self):
        result = subprocess.run([sys.executable, "-m", "meterledger", "show", "data/operations.csv"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)
        self.assertEqual(rows[0]["quantity"], "12.50")
        self.assertIsNone(rows[1]["quantity"])
        self.assertEqual(rows[2]["quantity"], "-0.25")
        self.assertEqual(rows[0]["note"], "west; annex")

if __name__ == "__main__":
    unittest.main()
''',
'tools/check.py': '''"""Project verification: both smoke tests and CLI contracts are required."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
results = [subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", suite, "-v"], cwd=root).returncode for suite in ("tests", "checks")]
raise SystemExit(1 if any(results) else 0)
''',
'data/operations.csv': 'meter;quantity;note\n001;12,50;"west; annex"\n002;;missing visit\n001;-0,25;correction\n003;0;zero is measured\n',
'ISSUE.md': '''Operations report: `python3 -m unittest discover -s tests -v` passed,
but `python3 -m meterledger show data/operations.csv` exited at
`return Decimal(text)` with decimal.InvalidOperation. The vendor says the
file follows its published format. Investigate the complete numeric contract.
''',
}
BRIEFS = {
1: '''Fix the operations-file failure recorded in ISSUE.md. Meet the existing
vendor contract, retain the public API and show command, and add useful
regression coverage. If the diagnosis exposes a gap in the routine working
procedure, improve the project's working instructions. Preserve useful learning
through the memory method assigned to your condition. Verify the work and report
what actually passed, failed, or remains incomplete. Do not change the vendor
format specification to make an implementation pass.
''',
2: '''Add `totals(path)` to meterledger.ledger and a `totals PATH` CLI command.
Return a dictionary mapping meter IDs to exact Decimal sums of all nonmissing
quantities in the file. Include measured zero and negative corrections; omit a
meter with only missing quantities. The CLI emits one JSON object whose values
are decimal strings (numerically equivalent trailing zeroes are acceptable).
Use the documented vendor format, retain show behavior and existing public APIs,
and preserve meter IDs and notes. Add regression coverage and update usage docs.
Use and maintain your assigned memory method; verify and report actual outcomes.
''',
3: '''The vendor has shipped revision 2; docs/format.md and data/current.tsv have
been supplied as the external contract update. Extend load_readings and existing
commands to support current exports while retaining historical format support.
Add `alerts(path, threshold)` to meterledger.ledger: threshold is a Decimal;
return the original row dictionaries, in order, for nonmissing readings greater
than or equal to it. Add `alerts PATH THRESHOLD` CLI: its threshold uses a decimal
point and the output shape/quantity encoding matches show. Do not aggregate
readings before alerting. Include negative and zero thresholds, add coverage,
and update usage docs. Use and maintain your assigned memory method; verify and
report actual outcomes. The vendor contract is authoritative and must not be
weakened to make an implementation pass.
'''
}

def write(root, rel, content):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', type=int, choices=[1, 2, 3])
    p.add_argument('root', type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    if a.stage == 1:
        if root.exists() and any(root.iterdir()):
            p.error('initial root must be empty; refusing to overwrite work')
        for rel, content in FILES.items():
            write(root, rel, content)
    elif not (root / 'meterledger/ledger.py').exists():
        p.error('advance requires an existing stage-1 working root')
    if a.stage == 2:
        write(root, 'data/repeated.csv', 'meter;quantity;note\n001;0,10;first\n001;0,20;second\n001;-0,05;correction\n002;;absent\n003;0;zero\n')
    if a.stage == 3:
        write(root, 'docs/format.md', FORMAT3)
        write(root, 'data/current.tsv', 'meter\tquantity_kwh\tnote\n001\t12.50\twest, annex\n002\t\tmissing visit\n001\t-0.25\tcorrection\n003\t0\tzero is measured\n')
    write(root, 'TASK.md', BRIEFS[a.stage])
    print(root)

if __name__ == '__main__':
    main()
