import json
from datetime import datetime
from pathlib import Path
import shutil

import pytest
import yaml

from advisor import calendar, notifications
from advisor.accounts import state_path
from advisor.ledger import Ledger
from advisor.service import configuration
from src import advisor_refresh, calc, history, util
from tests.test_advisor_refresh import seed
from scripts import gold_closing


@pytest.fixture
def archived_day(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    (tmp_path / 'advisor').mkdir()
    shutil.copyfile(root / 'advisor/config.json', tmp_path / 'advisor/config.json')
    shutil.copyfile(root / 'holidays_tr.yaml', tmp_path / 'holidays_tr.yaml')
    state = state_path(tmp_path, configuration(tmp_path))
    ledger = Ledger(state / 'events.jsonl')
    ledger.add('session_check', 'friday', '2026-11-20T18:26:00+03:00',
               in_execution_window=True, expected_quotes=1, valid_quotes=1, decisions=1)
    ledger.save()
    sent = []

    class Response:
        status_code = 200

        def json(self):
            return {'ok': True, 'result': {'message_id': 412}}

    def post(*args, **kwargs):
        sent.append(kwargs['json']['text'])
        return Response()

    monkeypatch.setenv('TELEGRAM_BOT_TOKEN', 'test')
    monkeypatch.setenv('TELEGRAM_CHAT_ID', 'test')
    monkeypatch.setattr(notifications.requests, 'post', post)
    return tmp_path, state, ledger, sent


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=calendar.IST)


def test_delayed_friday_close_warns_once_without_new_quote_or_valuation(archived_day):
    root, state, before, sent = archived_day
    snapshot = {'market': 'gold', 'generated_at': '2026-11-20T18:26:00+03:00',
                'monitoring': {'phase': 'protection'}, 'health': {'ledger_hash': before.root_hash}}
    (state / 'latest.json').write_text(json.dumps(snapshot))
    # 3 Aralık üretimindeki 15 dakikalık gecikme artık pencereyi aşmıyor.
    workflow = yaml.safe_load((Path(__file__).resolve().parents[1] / '.github/workflows/portfolio.yml').read_text())
    schedule = workflow.get('on', workflow.get(True))['schedule']
    assert any(slot['cron'] == '2 20 * * 1-5' for slot in schedule)
    assert any(slot['cron'] == '0 4 * * 2-6' for slot in schedule)
    step = next(step for step in workflow['jobs']['portfolio']['steps'] if step.get('id') == 'closing')
    assert "'2 20 * * 1-5'" in step['if'] and "'2 20 * * 1-5'" in step['run']
    notify = next(step for step in workflow['jobs']['portfolio']['steps'] if 'python -m advisor notify' in step.get('run', ''))
    assert "steps.cycle.outcome == 'success'" in notify['if']
    assert gold_closing.run(root, at('2026-11-20T23:17'), primary=True)['run_cycle']
    first = gold_closing.run(root, at('2026-11-21T00:07'), primary=False)
    assert first == {'run_cycle': False, 'sent': True, 'report_day': '2026-11-20'}
    assert not gold_closing.run(root, at('2026-11-21T00:18'), primary=True)['sent']
    assert not gold_closing.run(root, at('2026-11-22T00:07'), primary=False)['sent']
    assert not gold_closing.run(root, at('2026-11-23T10:15'), primary=True)['run_cycle']
    assert len(sent) == 1
    assert 'GÜN SONU · 2026-11-20' in sent[0]
    assert '1/1 çalışan işlem çevrimi' in sent[0]
    assert 'Kapanış fiyatı: doğrulanamadı.' in sent[0]
    after = Ledger(state / 'events.jsonl')
    assert after.events[:-1] == before.events
    assert after.events[-1]['kind'] == 'notification'
    assert after.events[-1]['data']['closing_complete'] is False
    assert after.events[-1]['data']['message_id'] == 412
    assert json.loads((state / 'latest.json').read_text()) == snapshot


def test_december_9_morning_upgrades_only_with_exact_sql_and_sealed_gram(archived_day, monkeypatch):
    root, state, ledger, sent = archived_day
    day = '2026-12-09'
    stamp = day + 'T23:17:00+03:00'
    quotes = {'GRAM': {'bid': 6000, 'ask': 6180, 'quoted_at': day + 'T23:10:00+03:00'}}
    ledger.add('quote_snapshot', 'gold-close-quote', stamp, quotes=quotes)
    ledger.add('session_check', 'gold-close-cycle', stamp, phase='valuation',
               expected_quotes=1, valid_quotes=1)
    ledger.save()
    snapshot = {'market': 'gold', 'generated_at': stamp, 'quotes': quotes,
                'analysis_date': '2026-12-08', 'monitoring': {'phase': 'valuation'},
                'health': {'expected_quotes': 1, 'quote_coverage': 1,
                           'expected_analysis_date': '2026-12-08', 'ledger_hash': ledger.root_hash},
                'strategy': {'equity_try': 60000, 'valuation_complete': True}, 'decisions': []}
    latest = state / 'latest.json'
    latest.write_text(json.dumps(snapshot))
    assert gold_closing.capture(root, at(stamp)) == day
    archived = state / 'closing' / (day + '.json')
    before = archived.read_bytes()
    latest.write_text(json.dumps(dict(snapshot, generated_at='2026-12-10T09:15:00+03:00')))

    evidence = root / 'prices'
    evidence.mkdir()
    seed(evidence)
    shutil.copyfile(evidence / 'config.yaml', root / 'config.yaml')
    sql = root / 'data/altin.sql'
    shutil.copyfile(evidence / 'data/altin.sql', sql)
    with sql.open('a') as handle:
        # Ertesi gün kaydı önceki seans boşluğunu örtemez.
        handle.write("\nINSERT INTO history_daily VALUES('2026-12-10', 4030, 48.8, 6320, 'GC=F');\n")
    night = at('2026-12-10T00:07')
    assert gold_closing.run(root, night, report_day=day)['sent']
    assert not Ledger(state / 'events.jsonl').events[-1]['data']['closing_complete']
    assert 'Beklenen SQL kapanışı doğrulanamadı.' in sent[-1]

    morning = at('2026-12-10T07:00')
    monkeypatch.setattr(util, 'utcnow', lambda: morning)
    monkeypatch.setattr(history, '_yf_ons_daily', lambda *a, **k: ({day: 4010}, 'GC=F'))
    monkeypatch.setattr(advisor_refresh.evds, 'fetch_series',
                        lambda *_a, **_k: [{'date': day, 'value': 48.8}])
    repaired = gold_closing.prepare(root, morning, report_day=day)
    assert repaired == {'run_cycle': False, 'report_day': day}
    with gold_closing.history.connection(root, 'gold') as con:
        prices = advisor_refresh.closed_prices(con, day, 31.1034768)
        assert prices['ons_usd'] == 4010
        assert prices['gram_teorik'] == pytest.approx(calc.theoretical_gram(4010, 48.8))

    wrong = dict(snapshot, quotes={'GRAM': dict(quotes['GRAM'], quoted_at='2026-12-10T06:55:00+03:00')})
    archived.write_text(json.dumps(wrong))
    assert not gold_closing.run(root, morning, report_day=day)['sent']
    archived.write_bytes(before)
    assert gold_closing.run(root, morning, report_day=day)['sent']
    completed = Ledger(state / 'events.jsonl')
    assert completed.events[:len(ledger.events)] == ledger.events
    assert all(event['kind'] == 'notification' for event in completed.events[len(ledger.events):])
    full = [event['data'] for event in completed.events if event['data'].get('closing_complete')]
    assert len(full) == 1
    assert full[0]['report_day'] == day and full[0]['message_id'] == 412
    assert full[0]['snapshot_ledger_hash'] == ledger.root_hash
    assert 'GÜN SONU · 2026-12-09' in sent[-1]
    assert not gold_closing.run(root, at('2026-12-10T07:45'), report_day=day)['sent']
    assert Ledger(state / 'events.jsonl').events == completed.events
    assert archived.read_bytes() == before
    assert len(sent) == 2
