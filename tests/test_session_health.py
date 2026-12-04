from datetime import date

from advisor.ledger import Ledger
from scripts.session_health import SPREAD_REASON, classify, last_sessions, sql_evidence


def test_spread_is_separate_and_receipt_must_link_a_cycle(tmp_path):
    day = '2026-12-03'
    ledger = Ledger(tmp_path / 'events.jsonl')
    at = day + 'T12:30:00+03:00'
    ledger.add('decision', 'gold', at, symbol='GRAM', code='data_block', reasons=[SPREAD_REASON])
    ledger.add('session_check', 'check', at, in_execution_window=True,
               valid_quotes=1, expected_quotes=1, data_blocked_symbols=['GRAM'])
    ledger.add('candidate_check', 'end', at, ok=True)
    anchor = ledger.root_hash
    ledger.add('notification', 'bad-receipt', at, closing_complete=True, report_day=day,
               snapshot_at=at, snapshot_ledger_hash='missing')
    _, linked, _, counts = classify(ledger.events, {day})
    assert not linked
    assert counts[day] == {'runs': 1, 'spread_runs': 1, 'data_runs': 0}
    ledger.add('notification', 'receipt', at, closing_complete=True, report_day=day,
               snapshot_at=at, snapshot_ledger_hash=anchor)
    ledger.add('session_check', 'failed-check', day + 'T13:00:00+03:00', in_execution_window=True,
               valid_quotes=0, expected_quotes=1, data_blocked_symbols=['GRAM'])
    _, linked, _, counts = classify(ledger.events, {day})
    assert linked[day]['key'] == 'receipt'
    assert counts[day] == {'runs': 2, 'spread_runs': 1, 'data_runs': 1}


def test_calendar_counts_missing_and_excludes_holidays():
    sessions = last_sessions(date(2026, 12, 5), {'holidays': ['2026-12-03']})
    assert len(sessions) == 20
    assert sessions[-1] == date(2026, 12, 4)
    assert date(2026, 12, 3) not in sessions


def test_gold_requires_expected_theoretical_source_and_positive_prices():
    import sqlite3
    con = sqlite3.connect(':memory:')
    con.executescript("""CREATE TABLE history_daily
        (date TEXT, ons_usd REAL, usdtry REAL, gram_teorik REAL, ons_source TEXT);
        INSERT INTO history_daily VALUES
        ('2026-12-01',3900,41,5141,'GC=F'),
        ('2026-12-02',3900,41,0,'GC=F'),
        ('2026-12-03',3900,41,5141,'XAUUSD=X');""")
    assert sql_evidence(con, 'gold', {'2026-12-01', '2026-12-02', '2026-12-03'}, None) == {'2026-12-01': True}


def test_late_delivery_counts_only_if_the_linked_snapshot_is_from_that_session(tmp_path):
    ledger = Ledger(tmp_path / 'events.jsonl')
    day = '2026-11-19'
    same_day = day + 'T22:00:00+03:00'
    next_day = '2026-11-20T02:15:00+03:00'
    for name, at in [('same', same_day), ('next', next_day)]:
        ledger.add('session_check', name, at)
        ledger.add('notification', name + '-receipt', next_day, report_day=day, closing_complete=True,
                   snapshot_at=at, snapshot_ledger_hash=ledger.root_hash)
    _, linked, historical, _ = classify(ledger.events, {day})
    assert linked[day]['key'] == 'same-receipt'
    assert historical[day]['key'] == 'next-receipt'


def test_actions_queue_uses_runner_start_and_skips_retries():
    from scripts.session_health import github_queue

    base = 'repos/owner/project/actions'
    created = '2026-12-07T04:25:00Z'
    health = {'id': 1, 'run_attempt': 1, 'created_at': created}
    portfolio = {'id': 2, 'run_attempt': 1, 'created_at': created}
    retry = {'id': 3, 'run_attempt': 2, 'created_at': created}
    responses = {
        base + '/runs/1': health,
        base + '/runs/1/attempts/1/jobs': {
            'jobs': [{'started_at': '2026-12-07T04:25:13Z', 'conclusion': None}]},
        base + '/runs/2/attempts/1/jobs': {
            'jobs': [{'started_at': '2026-12-07T04:25:04Z', 'conclusion': 'success'}]},
        base + '/workflows/portfolio.yml/runs?branch=main&status=completed&per_page=8': {
            'workflow_runs': [portfolio, retry]},
    }
    assert github_queue('owner/project', '1', 1, responses.__getitem__) == {
        'health_seconds': 13, 'portfolio_samples': 1,
        'portfolio_median_seconds': 4, 'portfolio_max_seconds': 4}
