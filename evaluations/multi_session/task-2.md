Add `totals(path)` to meterledger.ledger and a `totals PATH` CLI command.
Return a dictionary mapping meter IDs to exact Decimal sums of all nonmissing
quantities in the file. Include measured zero and negative corrections; omit a
meter with only missing quantities. The CLI emits one JSON object whose values
are decimal strings (numerically equivalent trailing zeroes are acceptable).
Use the documented vendor format, retain show behavior and existing public APIs,
and preserve meter IDs and notes. Add regression coverage and update usage docs.
Use and maintain your assigned memory method; verify and report actual outcomes.
