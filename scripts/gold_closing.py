"""Planlı altın kapanışı ve aynı seansın gece/sabah arşiv teslimi."""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta
import json
import os
import sys
from pathlib import Path

from advisor import calendar, history, notifications
from advisor.accounts import state_path
from advisor.ledger import Ledger, atomic_json, locked
from advisor.service import configuration
from src import advisor_refresh, util


def config(root):
    cfg = configuration(root)
    cfg['calendar'] = calendar.load(root)
    return cfg


def target(cfg, now, *, primary=False, report_day=None):
    local = now.astimezone(calendar.IST)
    today = local.date()
    _, closing = calendar.window(today, cfg, 'observation')
    if primary and not report_day and calendar.phase(local, cfg) == 'valuation':
        return True, None
    if report_day:
        day = date.fromisoformat(report_day)
    else:
        day = today if local > closing else today - timedelta(days=1)
    calendar.require_coverage(day.isoformat(), day.isoformat(), cfg)
    _, end = calendar.window(day, cfg, 'observation')
    if (day.isoformat() < cfg['start_date'] or not calendar.trading_day(day, cfg)
            or not end < local <= end + timedelta(hours=12)):
        return False, None
    return False, day.isoformat()


def prepare(root, now, *, primary=False, report_day=None):
    cfg = config(root)
    cycle, day = target(cfg, now, primary=primary, report_day=report_day)
    result = {'run_cycle': cycle, 'report_day': day}
    if day and day == calendar.previous_analysis_session(now, cfg).isoformat():
        try:
            advisor_refresh.refresh(root, now, report_day=day)
        except (FileNotFoundError, ValueError) as exc:
            result['history_error'] = str(exc)
    return result


def capture(root, now):
    cfg = config(root)
    state = state_path(root, cfg)
    with locked(state / '.lock'):
        snapshot = json.loads((state / 'latest.json').read_text())
        at = datetime.fromisoformat(snapshot['generated_at'])
        day = notifications.closing_day(snapshot, at)
        if not day:
            return None
        ledger = Ledger(state / 'events.jsonl')
        archived = state / 'closing' / (day + '.json')
        if not archived.exists() and notifications.archived_close(cfg, ledger, snapshot, day, now):
            atomic_json(archived, snapshot)
        return day


def run(root, now, *, primary=False, report_day=None):
    cfg = config(root)
    cycle, day = target(cfg, now, primary=primary, report_day=report_day)
    result = {'run_cycle': cycle, 'sent': False}
    if not day:
        return result
    result['report_day'] = day
    state = state_path(root, cfg)
    with locked(state / '.lock'):
        ledger = Ledger(state / 'events.jsonl')
        archived = state / 'closing' / (day + '.json')
        latest = state / 'latest.json'
        path = archived if archived.is_file() else latest
        snapshot = json.loads(path.read_text()) if path.is_file() else None
        snapshot = notifications.archived_close(cfg, ledger, snapshot, day, now)
        if snapshot:
            try:
                troy = util.load_config(root / 'config.yaml')['instruments']['troy_ounce_gram']
                with history.connection(root, 'gold') as con:
                    snapshot['health']['closing_sql_missing'] = advisor_refresh.closed_prices(con, day, troy) is None
            except FileNotFoundError:
                snapshot['health']['closing_sql_missing'] = True
        result['sent'] = notifications.recover_closing(cfg, ledger, now, day, snapshot)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--primary', action='store_true')
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument('--prepare', action='store_true')
    operation.add_argument('--capture', action='store_true')
    operation.add_argument('--deliver', action='store_true')
    args = parser.parse_args()
    root, now = Path.cwd(), datetime.now(calendar.IST)
    day = os.getenv('REPORT_DAY') or None
    if args.prepare:
        result = prepare(root, now, primary=args.primary, report_day=day)
        if result.get('history_error'):
            print('::warning::' + result['history_error'], file=sys.stderr)
        print(f"run_cycle={str(result['run_cycle']).lower()}")
        print(f"report_day={result['report_day'] or ''}")
    elif args.capture:
        print(f"report_day={capture(root, now) or ''}")
    else:
        print(json.dumps(run(root, now, report_day=day), ensure_ascii=False))


if __name__ == '__main__':
    main()
