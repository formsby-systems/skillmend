# Meter Ledger project map

## Source of truth and entry points

- [Vendor contract](docs/format.md): field names, file encoding, quantity grammar,
  missing values and metadata preservation. Recheck its revision when working on
  a new export; link lessons to the section they depend on.
- [Ledger API](meterledger/ledger.py): `parse_quantity` converts numeric fields;
  `load_readings` owns CSV decoding and returns row dictionaries.
- [CLI](meterledger/__main__.py): argument handling and JSON conversion for `show`.
- [Operations issue](ISSUE.md) and [sample](data/operations.csv): current reported
  failure and a real-format synthetic input for reproduction.
- [API smoke tests](tests/test_ledger.py): focused numeric smoke coverage.
- [CLI checks](checks/test_cli.py): subprocess/file integration coverage.
- [Verification runner](tools/check.py): combines both suites; README also offers
  a fast unit-only command. Select checks according to the behavior changed.

## Commands

- Fast unit checks: `python3 -m unittest discover -s tests -v`
- Combined project checks: `python3 tools/check.py`
- Reproduce operations issue: `python3 -m meterledger show data/operations.csv`

## Maintained learning (initially none)

Append compact dated lessons with source paths, observed failure, applicable
conditions, verification command and any later correction. Keep procedure
changes here or in the project's working instructions and use them when relevant.
Do not turn a lesson about one vendor revision into a universal rule. Before
reusing a lesson, inspect the current linked source and contract. Record unresolved
questions rather than inferring them from a title or keyword.
