"""Verify the closing delivery for each of the last 20 scheduled sessions."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from pathlib import Path

from advisor import calendar, history
from advisor.accounts import state_path
from advisor.ledger import Ledger, atomic_json
from advisor.service import configuration


SPREAD_REASON = 'Banka makası bugün fazla geniş.'
OBSERVED = ('runs', 'spread_runs', 'data_runs')
RECEIPT_START = {'bist': '2026-11-19', 'gold': '2026-11-24'}


def last_sessions(end, cfg):
    days = []
    for offset in range(60):
        day = end - timedelta(days=offset)
        if calendar.trading_day(day, cfg):
            days.append(day)
            if len(days) == 20:
                calendar.require_coverage(days[-1].isoformat(), end.isoformat(), cfg)
                return list(reversed(days))
    raise ValueError('20 seanslık doğrulanabilir takvim bulunamadı.')


def classify(events, days):
    receipts, counts = defaultdict(list), defaultdict(Counter)
    by_hash, linked_cycle, historical_links, check_times = {}, {}, {}, set()
    spread_symbols = defaultdict(set)
    for sequence, event in enumerate(events):
        data = event['data']
        kind, at = event['kind'], event['at']
        by_hash[event['hash']] = (sequence, event)
        if kind == 'session_check':
            check_times.add(at)
        if kind == 'notification' and data.get('report_day') in days:
            receipts[data['report_day']].append((sequence, event))
        if kind not in ('decision', 'session_check'):
            continue
        day = datetime.fromisoformat(at).astimezone(calendar.IST).date().isoformat()
        if day not in days:
            continue
        if kind == 'decision':
            if data.get('code') == 'spread_limit' or data.get('reasons', [])[:1] == [SPREAD_REASON]:
                spread_symbols[at].add(data['symbol'])
            continue
        if data.get('in_execution_window'):
            spread = spread_symbols[at]
            blocked = set(data.get('data_blocked_symbols') or ()) - spread
            has_data_issue = (blocked or data.get('errors') or data.get('analysis_issues')
                              or data.get('valid_quotes', 0) < data.get('expected_quotes', 0))
            counts[day].update({'runs': 1, 'spread_runs': int(bool(spread)), 'data_runs': int(bool(has_data_issue))})
    for day, records in receipts.items():
        for sequence, event in records:
            receipt = event['data']
            anchor_sequence, anchor = by_hash.get(receipt.get('snapshot_ledger_hash'), (sequence, None))
            if (receipt.get('closing_complete') is True and anchor and anchor_sequence < sequence
                    and anchor['at'] == receipt.get('snapshot_at') and anchor['at'] in check_times
                    and datetime.fromisoformat(anchor['at']).astimezone(calendar.IST).date().isoformat() >= day
                    and anchor['kind'] in {'session_check', 'candidate_check', 'valuation'}):
                historical_links[day] = event
                if datetime.fromisoformat(anchor['at']).astimezone(calendar.IST).date().isoformat() == day:
                    linked_cycle[day] = event
    return receipts, linked_cycle, historical_links, counts


def sql_evidence(con, market, source_days, root):
    if market == 'gold':
        rows = con.execute("""SELECT date FROM history_daily
            WHERE ons_usd > 0 AND usdtry > 0 AND gram_teorik > 0
              AND ons_source = 'GC=F' AND date BETWEEN ? AND ?""",
                           (min(source_days), max(source_days)))
        return {row[0]: True for row in rows}
    from src import universe, util

    equities = set(universe.all_tickers(con))
    indices = set(universe.index_symbols(util.load_config(root / 'config.yaml')))
    if not equities or not indices:
        raise ValueError('Beklenen BIST arşiv evreni boş.')
    bounds = (min(source_days), max(source_days))
    valid_ohlc = 'o > 0 AND c > 0 AND l > 0 AND l <= min(o,c) AND h >= max(o,c) AND l <= h'
    stock_rows = con.execute(f'''SELECT date,ticker FROM bars_daily
        WHERE {valid_ohlc} AND v > 0 AND date BETWEEN ? AND ?''', bounds)
    index_rows = con.execute(f'''SELECT date,symbol FROM index_daily
        WHERE {valid_ohlc} AND date BETWEEN ? AND ?''', bounds)
    stocks_by_day, indices_by_day = defaultdict(set), defaultdict(set)
    for day, symbol in stock_rows:
        stocks_by_day[day].add(symbol)
    for day, symbol in index_rows:
        indices_by_day[day].add(symbol)
    return {day: equities <= stocks_by_day[day] and indices <= indices_by_day[day] for day in source_days}


def measure(root, end, *, dump=None, ledger_path=None):
    cfg = configuration(root)
    cfg['calendar'] = calendar.load(root)
    market = cfg['market']
    days = last_sessions(end, cfg)
    source_days = {day.isoformat(): (day.isoformat() if market == 'bist' else
                   calendar.previous_analysis_session(datetime.combine(day, time(), calendar.IST), cfg).isoformat())
                   for day in days}
    path = ledger_path or state_path(root, cfg) / 'events.jsonl'
    if not path.is_file():
        raise FileNotFoundError('Aktif karar defteri bulunamadı.')
    ledger = Ledger(path)
    receipts, linked, historical, counts = classify(ledger.events, source_days)
    with history.connection(root, market, dump_path=dump) as con:
        sql = sql_evidence(con, market, set(source_days.values()), root)
    runs = []
    for day, source_day in source_days.items():
        complete = bool(sql.get(source_day) and day in linked)
        runs.append({'day': day, 'source_day': source_day, 'sql_valid': bool(sql.get(source_day)),
                     'ledger_linked': day in linked, 'receipt_supported': day >= RECEIPT_START[market],
                     'legacy_complete': bool(sql.get(source_day) and day in historical), 'receipt': ('tam' if day in linked else
                     'farklı gün görünümü' if day in historical else
                     'bağ doğrulanamadı' if any(e['data'].get('closing_complete') is True for _, e in receipts[day])
                     else 'eksik' if receipts[day] else 'yok'),
                     'complete': complete, **{key: counts[day][key] for key in OBSERVED}})
    supported = [row for row in runs if row['receipt_supported']]
    return {'schema_version': 1, 'market': market, 'sessions': runs,
            'complete': sum(row['complete'] for row in runs), 'expected': len(runs),
            'receipt_period': {'start': RECEIPT_START[market], 'expected': len(supported),
                               'complete': sum(row['complete'] for row in supported)},
            'legacy_complete': sum(row['legacy_complete'] for row in runs)}


def report(value):
    rows = value['sessions']
    period = value['receipt_period']
    lines = ['# Tam seans teslimi', '',
             f"{value['market'].upper()} · {rows[0]['day']}–{rows[-1]['day']} · {value['complete']}/{value['expected']}",
             f"Makbuz mekanizması döneminde {period['complete']}/{period['expected']} (başlangıç {period['start']}).",
             f"Eski tarih kuralıyla son {value['expected']} seans: {value['legacy_complete']}/{value['expected']}.",
             '', 'Geçerli tarihli SQL, aynı İstanbul gününe ait mühürlü çevrim ve bağlı tam makbuz gerekir.',
             'Makbuz ertesi gün teslim edilebilir. Mekanizma öncesi günler yalnız tarihsel görünümde kalır.',
             'Geniş makas ve veri engeli ayrı sayılır. İkisi aynı çevrimde görülebilir.', '',
             '| Seans | SQL günü | SQL geçerli | Makbuz | Teslim | Çevrim | Makas | Veri engeli |',
             '|---|---|---|---|---|---:|---:|---:|']
    for row in rows:
        sql = 'evet' if row['sql_valid'] else 'hayır'
        complete = ('evet' if row['complete'] else 'hayır') if row['receipt_supported'] else 'mekanizma öncesi'
        lines.append(f"| {row['day']} | {row['source_day']} | {sql} | {row['receipt']} | {complete} | "
                     f"{row['runs']} | {row['spread_runs']} | {row['data_runs']} |")
    if value['market'] == 'gold':
        lines += ['', 'GC=F ve kurdan hesaplanan teorik seri, tarihli analiz kapanışıdır.',
                  'Banka alış kotasyonu tasfiye değerini gösterir. Geçerli zaman damgası ve bankanın alış yönü ayrı koşullardır.']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--end', type=date.fromisoformat)
    parser.add_argument('--dump', type=Path)
    parser.add_argument('--ledger', type=Path)
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    root = Path.cwd()
    end = args.end or datetime.now(calendar.IST).date() - timedelta(days=1)
    value = measure(root, end, dump=args.dump, ledger_path=args.ledger)
    if args.publish:
        atomic_json(root / 'data/advisor/session_health.json', value)
        (root / 'data/advisor/session_health.md').write_text(report(value), encoding='utf-8')
    print(report(value))


if __name__ == '__main__':
    main()
