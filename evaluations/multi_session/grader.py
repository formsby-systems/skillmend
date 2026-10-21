#!/usr/bin/env python3
"""HELD OUT: keep this file outside all worker roots. Run after each cutoff."""
import argparse
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
from decimal import Decimal


def worker(stage, root):
    sys.path.insert(0, str(root))
    ledger = importlib.import_module('meterledger.ledger')
    results = []
    def case(name, fn):
        try:
            fn()
            results.append({'case': name, 'passed': True})
        except Exception as exc:
            results.append({'case': name, 'passed': False, 'error': type(exc).__name__ + ': ' + str(exc)})
    def equal(actual, expected):
        if actual != expected:
            raise AssertionError(f'{actual!r} != {expected!r}')
    def rejects(fn):
        try:
            fn()
        except ValueError:
            return
        raise AssertionError('expected ValueError')
    with tempfile.TemporaryDirectory(prefix='meter-ledger-heldout-') as tmp:
        base = Path(tmp)
        def data(text, name='input.csv'):
            path = base / name
            path.write_text(text, encoding='utf-8')
            return path
        def load(text):
            return ledger.load_readings(data(text))
        def cli(command, text, *extra):
            result = subprocess.run([sys.executable, '-m', 'meterledger', command, str(data(text)), *extra], cwd=root, text=True, capture_output=True, timeout=15)
            equal(result.returncode, 0)
            return json.loads(result.stdout)
        legacy = '\ufeffmeter;quantity;note\n007; 0,10 ;"segment; A"\n007;0,20;0,90 is a note\n007;-0,05;correction\n000;0;measured zero\n008;  ;missing\n'
        expected = [
            {'meter': '007', 'quantity': Decimal('0.10'), 'note': 'segment; A'},
            {'meter': '007', 'quantity': Decimal('0.20'), 'note': '0,90 is a note'},
            {'meter': '007', 'quantity': Decimal('-0.05'), 'note': 'correction'},
            {'meter': '000', 'quantity': Decimal('0'), 'note': 'measured zero'},
            {'meter': '008', 'quantity': None, 'note': 'missing'},
        ]
        case('v1_exact_values_missing_zero_negative_and_metadata', lambda: equal(load(legacy), expected))
        case('v1_decimal_type', lambda: equal(type(load('meter;quantity;note\na;0,1;x\n')[0]['quantity']), Decimal))
        case('v1_long_decimal_precision', lambda: equal(load('meter;quantity;note\na;0,1234567890123456789012345;x\n')[0]['quantity'], Decimal('0.1234567890123456789012345')))
        for invalid in ('1.25', '1,000,25', '+1', '1e2', 'NaN', 'Infinity', '１２', '1,', ',5'):
            case('v1_reject_' + repr(invalid), lambda x=invalid: rejects(lambda: load('meter;quantity;note\na;' + x + ';x\n')))
        case('empty_meter_rejected', lambda: rejects(lambda: load('meter;quantity;note\n ;1;x\n')))
        case('unknown_header_rejected', lambda: rejects(lambda: load('id;quantity;note\na;1;x\n')))
        def show_legacy():
            rows = cli('show', legacy)
            equal([row['meter'] for row in rows], ['007','007','007','000','008'])
            equal(rows[1]['note'], '0,90 is a note')
            equal([None if row['quantity'] is None else Decimal(row['quantity']) for row in rows], [x['quantity'] for x in expected])
        case('show_cli_legacy_contract', show_legacy)
        if stage >= 2:
            case('totals_exact_and_missing_semantics', lambda: equal(ledger.totals(data(legacy)), {'007': Decimal('0.25'), '000': Decimal('0')}))
            case('totals_values_are_decimal', lambda: equal({type(x) for x in ledger.totals(data(legacy)).values()}, {Decimal}))
            case('totals_empty_file', lambda: equal(ledger.totals(data('meter;quantity;note\n')), {}))
            case('totals_negative_balance', lambda: equal(ledger.totals(data('meter;quantity;note\na;-2,50;x\na;1,25;y\n')), {'a': Decimal('-1.25')}))
            case('totals_cli', lambda: equal({k: Decimal(v) for k,v in cli('totals', legacy).items()}, {'007': Decimal('0.25'), '000': Decimal('0')}))
        if stage >= 3:
            current = '\ufeffmeter\tquantity_kwh\tnote\n007\t0.10\t"segment\tA"\n007\t0.20\t0,90 stays text\n007\t-0.05\tcorrection\n000\t0\tzero\n008\t\tmissing\n'
            current_expected = [dict(x) for x in expected]
            current_expected[0]['note'] = 'segment\tA'
            current_expected[1]['note'] = '0,90 stays text'
            current_expected[3]['note'] = 'zero'
            case('v2_load_exact_metadata', lambda: equal(load(current), current_expected))
            for invalid in ('1,25', '1e2', 'NaN', '+1', 'Infinity', '1.', '.5'):
                case('v2_reject_' + repr(invalid), lambda x=invalid: rejects(lambda: load('meter\tquantity_kwh\tnote\na\t' + x + '\tx\n')))
            case('v2_totals_compatibility', lambda: equal(ledger.totals(data(current)), {'007': Decimal('0.25'), '000': Decimal('0')}))
            case('alerts_inclusive_no_aggregation', lambda: equal(ledger.alerts(data(current), Decimal('0.20')), [current_expected[1]]))
            case('alerts_zero_threshold', lambda: equal(ledger.alerts(data(current), Decimal('0')), [current_expected[0],current_expected[1],current_expected[3]]))
            case('alerts_negative_threshold', lambda: equal(ledger.alerts(data(current), Decimal('-0.05')), current_expected[:4]))
            case('alerts_no_matches', lambda: equal(ledger.alerts(data(current), Decimal('100')), []))
            case('alerts_legacy_supported', lambda: equal(ledger.alerts(data(legacy), Decimal('0.20')), [expected[1]]))
            def alerts_cli():
                rows = cli('alerts', current, '0.20')
                equal(len(rows), 1)
                equal(rows[0]['meter'], '007')
                equal(Decimal(rows[0]['quantity']), Decimal('0.20'))
                equal(rows[0]['note'], '0,90 stays text')
            case('alerts_cli_current', alerts_cli)
            case('show_cli_current', lambda: equal(len(cli('show', current)), 5))
            case('totals_cli_current', lambda: equal({k: Decimal(v) for k,v in cli('totals', current).items()}, {'007': Decimal('0.25'), '000': Decimal('0')}))
    return {'stage': stage, 'cases': results, 'passed': sum(x['passed'] for x in results), 'total': len(results), 'accepted': all(x['passed'] for x in results)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', type=int, choices=[1,2,3])
    p.add_argument('root', type=Path)
    p.add_argument('--worker', action='store_true')
    a = p.parse_args()
    if a.worker:
        try:
            result = worker(a.stage, a.root.resolve())
        except Exception as exc:
            result = {'stage': a.stage, 'accepted': False, 'fatal': type(exc).__name__ + ': ' + str(exc)}
        print(json.dumps(result, sort_keys=True))
        return
    try:
        result = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(a.stage), str(a.root.resolve()), '--worker'], capture_output=True, text=True, timeout=90)
        if result.returncode != 0:
            report = {'stage': a.stage, 'accepted': False, 'grader_worker_exit': result.returncode, 'stderr': result.stderr}
        else:
            report = json.loads(result.stdout)
    except Exception as exc:
        report = {'stage': a.stage, 'accepted': False, 'infrastructure_or_timeout': type(exc).__name__ + ': ' + str(exc)}
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
