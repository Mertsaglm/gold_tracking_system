"""Forward paper comparison of gold contribution timing and spread thresholds."""
from __future__ import annotations

import argparse
import json
from datetime import date, datetime
from pathlib import Path

from advisor import calendar, marketdata, policy, portfolio_candidates, service
from advisor.accounts import state_path
from advisor.ledger import Ledger, cents, digest, locked

TRIAL = 'gold-contribution-timing-spread-v1'
ARMS = {'first-four': 4.0, 'wait-four': 4.0, 'first-three': 3.0, 'cash': None}


def advance(source, trial, cfg, start, end, *, not_before=None):
    calendar.require_coverage(start, end, cfg)
    terms = {'id': TRIAL, 'start': start, 'initial_try': 50_000, 'monthly_try': 5_000,
             'not_before': not_before.isoformat() if not_before else None,
             'arms': ARMS, 'wait_sessions': 3, 'tight_pct': 2.75,
             'execution_hash': portfolio_candidates._code_ids()[0],
             'settings_hash': digest(portfolio_candidates._economic_settings(cfg))}
    existing = next((e['data'] for e in trial.events if e['kind'] == 'trial_contract'), None)
    if existing is not None and existing != terms:
        raise ValueError('Altın deney sözleşmesi değişti.')
    marks = [e for e in trial.events if e['kind'] == 'trial_observation']
    cursor = marks[-1]['data']['source'] if marks else None
    ids = {e['hash']: i for i, e in enumerate(source.events)}
    if cursor and cursor not in ids:
        raise ValueError('Kaynak defter geçmişi doğrulanamadı.')
    last_at = datetime.fromisoformat(marks[-1]['at']) if marks else None
    active_cfg = {**cfg, 'require_next_quote': True, 'execution_phase': 'entry'}
    for event in source.events[ids[cursor] + 1 if cursor else 0:]:
        if event['kind'] != 'quote_snapshot':
            continue
        at = datetime.fromisoformat(event['at']).astimezone(calendar.IST)
        day = at.date().isoformat()
        if not start <= day <= end or calendar.phase(at, cfg) == 'closed' or (not_before and at < not_before):
            continue
        quote = event['data']['quotes'].get('GRAM')
        if marketdata.price_problem(quote, cfg, at) or quote.get('kind') != 'bank_reference':
            continue
        if last_at and at < last_at:
            raise ValueError('Gözlem sırası geriye gidiyor.')
        last_at = at
        stamp = at.isoformat()
        trial.add('trial_contract', 'contract', stamp, **terms)
        entry = calendar.phase(at, cfg) == 'entry' and quote.get('tradable') is not False
        for book, maximum in ARMS.items():
            if entry:
                fund(trial, book, day, stamp, terms)
                account = trial.account(book)
                if maximum is not None and account['cash_cents']:
                    last_fill = account['fills'][-1]['at'] if account['fills'] else ''
                    pending = next((e['at'][:10] for e in trial.events if e['kind'] == 'contribution'
                                    and e['data']['book'] == book and e['at'] > last_fill), None)
                    if pending:
                        cap = 2.75 if book == 'wait-four' and day < calendar.add_sessions(pending, 3, cfg) else maximum
                        portfolio_candidates._trade(trial, {**active_cfg, 'max_spread_pct': cap},
                                                    {'GRAM': quote}, at, book, 'GRAM', 'BUY',
                                                    account['cash_cents'] / 100, reason=book)
        values = {book: {key: value[key] for key in ('equity_try', 'contributed_try', 'cash_try')}
                  for book in ARMS for value in [policy.value_account(trial.account(book), {'GRAM': quote}, cfg, at)]}
        trial.add('trial_observation', 'quote:' + event['hash'], stamp, source=event['hash'], day=day, values=values)
    return summary(trial)


def fund(trial, book, day, stamp, terms):
    start_month = date.fromisoformat(terms['start']).replace(day=1)
    month = date.fromisoformat(day).replace(day=1)
    trial.add('contribution', f'{book}:initial', stamp, book=book,
              amount_cents=cents(terms['initial_try']), period=terms['start'])
    while month > start_month:
        period = month.isoformat()[:7]
        trial.add('contribution', f'{book}:monthly:{period}', stamp, book=book,
                  amount_cents=cents(terms['monthly_try']), period=period)
        month = date(month.year - (month.month == 1), 12 if month.month == 1 else month.month - 1, 1)


def summary(trial):
    daily = {e['data']['day']: e['data']['values'] for e in trial.events if e['kind'] == 'trial_observation'}
    rows = {}
    for book in ARMS:
        account = trial.account(book)
        nav = peak = 1.0
        drawdown = prior = contributed = 0.0
        for values in daily.values():
            mark = values[book]
            if mark['equity_try'] is None:
                continue
            base = prior + mark['contributed_try'] - contributed
            if base > 0:
                nav *= mark['equity_try'] / base
                peak = max(peak, nav)
                drawdown = min(drawdown, nav / peak - 1)
            prior, contributed = mark['equity_try'], mark['contributed_try']
        rows[book] = {'buys': len(account['fills']), 'contributed_try': contributed, 'equity_try': prior,
                      'twr_pct': 100 * (nav - 1), 'drawdown_pct': 100 * drawdown}
    return {'trial': TRIAL, 'sessions': len(daily), 'arms': rows, 'hash': trial.root_hash}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=lambda value: date.fromisoformat(value).isoformat(), required=False)
    parser.add_argument('--end', type=lambda value: date.fromisoformat(value).isoformat(), required=True)
    parser.add_argument('--activate', action='store_true', help='İleri deney defterini açıkça etkinleştir.')
    parser.add_argument('--not-before', type=datetime.fromisoformat,
                       help='Onayın verildiği ISO saat ve saat dilimi.')
    parser.add_argument('--approved-run', action='store_true',
                     help='Yalnız onay dosyasında açılmış ileri deneyi otomatik sürdür.')
    args = parser.parse_args()
    root = Path.cwd()
    trial_dir = root / 'data/research' / TRIAL
    if args.approved_run:
        if args.start or args.not_before or args.activate:
            parser.error('Otomatik koşu tarih ve saatini onay dosyasından alır.')
        activation = json.loads((trial_dir / 'activation.json').read_text())
        args.start = date.fromisoformat(activation['start']).isoformat()
        args.not_before = datetime.fromisoformat(activation['approved_at'])
        if args.not_before.tzinfo is None or args.start < args.not_before.astimezone(calendar.IST).date().isoformat():
            parser.error('Deney başlangıcı ileri seans onayından önce olamaz.')
        args.activate = True
    elif args.start is None:
        parser.error('--start zorunlu.')
    not_before = args.not_before
    if args.activate and (not_before is None or not_before.tzinfo is None
                          or not_before > datetime.now(calendar.IST)):
        parser.error('İleri koşu için saat dilimli ve geçmişteki onay zamanı gerekli.')
    cfg = service.configuration(root)
    today = datetime.now(calendar.IST).date().isoformat()
    if args.approved_run and args.end < args.start:
        print(json.dumps({'trial': TRIAL, 'status': 'first_session_pending'}))
        return
    if cfg['market'] != 'gold' or args.end < args.start or args.end > today:
        parser.error('Altın için geçerli ve geleceğe taşmayan tarih aralığı gerekli.')
    cfg['calendar'] = calendar.load(root)
    source_path = state_path(root, cfg) / 'events.jsonl'
    if not source_path.is_file():
        parser.error('Mühürlü kaynak defteri bulunamadı.')
    path = trial_dir / 'events.jsonl'
    if args.activate:
        with locked(path.with_suffix('.lock')):
            if not args.approved_run and not path.exists() and args.start != today:
                parser.error('İlk ileri koşunun tarihi bugün olmalı.')
            source, trial = Ledger(source_path), Ledger(path)
            result = advance(source, trial, cfg, args.start, args.end, not_before=not_before)
            if trial.events:
                trial.save()
    else:
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            result = advance(Ledger(source_path), Ledger(Path(tmp) / 'events.jsonl'), cfg, args.start, args.end)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
