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


def test_automatic_trial_is_independent_and_approval_gated():
    from pathlib import Path
    import yaml

    root = Path(__file__).resolve().parents[1] / '.github/workflows'
    trial = yaml.safe_load((root / 'independent-trial.yml').read_text())
    assert trial['concurrency']['group'] != 'repo-commit'
    assert trial['permissions'] == {'contents': 'write'}
    assert trial.get('on', trial.get(True))['schedule']
    job, = trial['jobs'].values()
    assert job['if'] == "github.ref == 'refs/heads/main'"
    assert 'activation.json' in job['steps'][1]['run']
    assert all(step['if'] == "steps.approval.outputs.active == 'true'" for step in job['steps'][2:])
    assert job['steps'][-1]['shell'] == 'bash'
    execution = job['steps'][-1]['run']
    assert 'git add "$TRIAL_DIR/latest.json"' in execution
    assert 'git add "$TRIAL_DIR/events.jsonl"' in execution
    assert 'secrets.' not in execution
    assert all('independent-trial' not in (root / name).read_text()
               for name in ('portfolio.yml', 'daily.yml'))


def test_failed_trial_cannot_reach_git_publication(tmp_path, monkeypatch):
    import os
    from pathlib import Path
    import subprocess
    import yaml

    workflow = Path(__file__).resolve().parents[1] / '.github/workflows/independent-trial.yml'
    run = yaml.safe_load(workflow.read_text())['jobs']['observe']['steps'][-1]['run']
    commands = tmp_path / 'bin'
    commands.mkdir()
    for name, body in {'pip': 'exit 0', 'python': 'exit 41',
                       'date': 'echo 2026-12-07', 'git': 'touch git-called'}.items():
        file = commands / name
        file.write_text('#!/bin/sh\n' + body + '\n')
        file.chmod(0o755)
    monkeypatch.setenv('PATH', f'{commands}:{os.environ["PATH"]}')
    monkeypatch.setenv('RUNNER_TEMP', str(tmp_path))
    result = subprocess.run(['bash', '-eo', 'pipefail', '-c', run], cwd=tmp_path)
    assert result.returncode == 41
    assert not (tmp_path / 'git-called').exists()
