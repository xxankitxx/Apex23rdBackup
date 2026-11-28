"""Acceptance verdict, nightly CLI recovery and publication safety."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from apex import config
from apex.engine import conductor as c, learning

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'research'))
sys.path.insert(0, str(ROOT / 'research/forecast_lab'))
import nightly_all as nightly


def test_rejected_candidate_never_activates_and_old_dates_are_unchanged():
    pool = c.load_pool()
    assert c.pool_problems(pool) == []
    assert c.active_entries(pool, '2026-11-17', '') == c.active_entries(pool, '2026-11-16', '')
    assert c.active_entries(pool, '2026-11-18', '') == c.active_entries(pool, '2026-11-16', '')
    assert all(m.get('rule') is None and c.tier_of(m) == 1 for m in c.active_entries(pool, '2026-11-17', ''))
    candidate = c.AdaptiveConductor('2026-11-17', list(config.VARIANTS), 'candidate', 'conductor_candidate', log_dir='')
    assert candidate.members[0]['book'] == 'st15_c20_9y'
    assert candidate.members[-1]['book'] == 'lvl_trail_re'
    assert 'rejected' in '\n'.join(learning.brake_lines({})).lower()
    assert 'not started' in '\n'.join(learning.brake_lines({})).lower()


def test_later_approval_is_required_to_end_rejection():
    pool = c.load_pool()
    pool['activation_decisions'] = pool['activation_decisions'] + [{'from': '2026-11-20', 'status': 'approved'}]
    assert c.active_entries(pool, '2026-11-19', '')[0]['book'] == 'c20_9y'
    assert c.active_entries(pool, '2026-11-20', '')[0]['book'] == 'st15_c20_9y'
    pool['activation_decisions'].append({'from': 'bad', 'status': 'rejected'})
    assert any('activation decision' in x for x in c.pool_problems(pool))


@pytest.mark.parametrize('name', ['reprice', 'straddle_clock'])
def test_nightly_cli_uses_days_and_keeps_per_day_output(name):
    step = next(s for s in nightly.STEPS if s[0] == name)
    calls = []
    def runner(cmd, **kw):
        calls.append(cmd)
        return SimpleNamespace(returncode=0)
    r = nightly.run_step(name, step[1], step[2], '2026-11-12', step[3], runner=runner)
    assert r['status'] == 'ok'
    assert calls[0][-2:] == ['--days', '2026-11-12']
    assert '2026-11-12.json' in calls[0][calls[0].index('--out') + 1]


def test_final_training_write_failure_preserves_installed_model(tmp_path, monkeypatch):
    import train
    import nightly as n
    old = tmp_path / 'brain.joblib'
    old.write_bytes(b'previous good model')
    monkeypatch.setattr(n, 'archive', lambda *args: None)
    monkeypatch.setattr(train.joblib, 'dump', lambda *args, **kwargs: (_ for _ in ()).throw(OSError('disk full')))
    with pytest.raises(OSError, match='disk full'):
        train.save_final({'meta': {'hash': 'test'}}, str(tmp_path))
    assert old.read_bytes() == b'previous good model'


def test_morning_state_is_not_overwritten_or_fabricated_after_open(tmp_path):
    from datetime import datetime
    from apex.forecast_lab import live
    lab = SimpleNamespace(to_json=lambda: {'day': '2026-11-16', 'marker': 1})
    assert live.save_morning_state(lab, datetime(2026, 11, 17, 9, 0), str(tmp_path)) == 'morning state preserved'
    path = tmp_path / 'state_morning_2026-11-17.json'
    before = path.read_bytes()
    lab.to_json = lambda: {'marker': 2}
    assert 'already' in live.save_morning_state(lab, datetime(2026, 11, 17, 9, 10), str(tmp_path))
    assert path.read_bytes() == before
    assert 'after market open' in live.save_morning_state(lab, datetime(2026, 11, 18, 10, 0), str(tmp_path))
    assert not (tmp_path / 'state_morning_2026-11-18.json').exists()


def test_failed_ancillary_is_retried_even_when_learning_has_no_missing_day(tmp_path, monkeypatch):
    from datetime import datetime
    import nightly_today
    root = tmp_path / 'repo'
    script = root / 'research/forecast_lab/reprice_study.py'
    script.parent.mkdir(parents=True)
    script.write_text('# test stand-in')
    data = tmp_path / 'data'
    data.mkdir()
    key = '2026-11-12 reprice'
    (data / 'nightly_status.json').write_text(json.dumps({'steps': {key: {'status': 'fail'}}}))
    monkeypatch.setattr(nightly_today, 'missing_days', lambda *a, **k: ([], []))
    monkeypatch.setattr(nightly, 'below_normal', lambda: None)
    calls = []
    def runner(cmd, **kw):
        calls.append(cmd)
        return SimpleNamespace(returncode=0)
    assert nightly.main([], now=datetime(2026, 11, 17, 1, tzinfo=nightly.IST), data=str(data), root=str(root), runner=runner) == 0
    st = json.loads((data / 'nightly_status.json').read_text())
    assert len(calls) == 1 and calls[0][-1] == '2026-11-12'
    assert st['pending_steps'] == {} and st['steps'][key]['status'] == 'ok'


def test_commentary_distinguishes_waiting_holding_and_stale():
    from apex.engine.decision_commentary import paragraph
    waiting = paragraph({'mode': 'WAITING', 'headline': 'No eligible trigger', 'books': [{'veto': 'Spread too wide'}]})
    assert 'Spread too wide' in waiting and 'does not become an order' in waiting
    holding = paragraph({'mode': 'HOLDING', 'hold': {'src': 'c20_9y', 'held_s': 900, 'nearest': 'stop'}})
    assert '15.0 minutes' in holding and 'does not mean it has fired' in holding
    assert 'fully current' in paragraph({'mode': 'HOLDING', 'hold': {'stale': True}})
