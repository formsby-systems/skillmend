The vendor has shipped revision 2; docs/format.md and data/current.tsv have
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
