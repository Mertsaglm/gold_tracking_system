from pathlib import Path

import pytest

from advisor import calendar, service
from advisor.ledger import Ledger
from scripts.independent_gold_trial import advance


def test_spread_and_wait_arms_share_capital_and_replay_is_idempotent(tmp_path):
    cfg = service.configuration(Path.cwd())
    cfg['calendar'] = calendar.load(Path.cwd())
    source, trial = Ledger(tmp_path / 'source'), Ledger(tmp_path / 'trial')
    for number, day in enumerate(('2026-12-03', '2026-12-04', '2026-12-07', '2026-12-08')):
        for minute in ('00', '05'):
            at = f'{day}T10:{minute}:00+03:00'
            source.add('quote_snapshot', at, at, quotes={'GRAM': {
                'bid': 100., 'ask': 103.5 if number < 3 else 103.2,
                'quoted_at': at, 'kind': 'bank_reference'}})
    result = advance(source, trial, cfg, '2026-12-03', '2026-12-08')
    assert result['sessions'] == 4
    assert {row['contributed_try'] for row in result['arms'].values()} == {50_000}
    assert trial.account('first-four')['fills'][0]['at'][:10] == '2026-12-03'
    assert trial.account('wait-four')['fills'][0]['at'][:10] == '2026-12-08'
    assert result['arms']['first-three']['buys'] == result['arms']['cash']['buys'] == 0
    assert advance(source, trial, cfg, '2026-12-03', '2026-12-08') == result
    with pytest.raises(ValueError, match='sözleşmesi'):
        advance(source, trial, cfg, '2026-12-02', '2026-12-08')
    assert not source.path.exists()
