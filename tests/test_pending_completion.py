import json
from types import SimpleNamespace
import pytest
import importlib.util
from pathlib import Path
from apex.engine import feature_quality, paper
from test_doc65_16nov import _two_tier, _enter, _ctx, _opt, T0


@pytest.mark.parametrize('fill', [True, False])
def test_takeover_keeps_original_until_replacement_fills(tmp_path, fill):
    pool, bs, c = _two_tier(tmp_path)
    c.day = '2026-11-18'
    put, call = _opt(25000, 'PE', 100), _opt(25000, 'CE', 150)
    _enter(c, bs, 'F', T0, put)
    c.step(bs['conductor'], bs, _ctx(T0 + 1, [put]))
    paper.request_entry(bs['M'], _ctx(T0 + 300, [put, call]), call, 'test')
    c.step(bs['conductor'], bs, _ctx(T0 + 300, [put, call]))
    assert bs['conductor'].pos['src'] == 'F' and not bs['conductor'].trades
    if fill:
        assert paper.try_fill_entry(bs['M'], _ctx(T0 + 301, [put, dict(call, age=.2)]))[0]
    else:
        bs['M'].ctl.pop('pending_entry')
    c.step(bs['conductor'], bs, _ctx(T0 + 301, [put, call]))
    assert bs['conductor'].pos['src'] == ('M' if fill else 'F')
    assert len(bs['conductor'].trades) == int(fill)
    if fill:
        from apex.conductor import account_sim
        paper.close_trade(bs['F'], _ctx(T0 + 400, [put]), 90, 'STOP', put)
        paper.close_trade(bs['M'], _ctx(T0 + 900, [call]), 165, 'TRAIL', call)
        c.step(bs['conductor'], bs, _ctx(T0 + 900, [put, call]))
        recorded = {n: {'trades': bs[n].trades} for n in ('M', 'F')}
        off = account_sim.simulate_day('2026-11-18', recorded, c.members, c.order,
                                      price_at=lambda held, when: put['bid'])
        assert [t['t_out'] for t in off['trades']] == [t['t_out'] for t in bs['conductor'].trades]
        assert [t['pnl_rs'] for t in off['trades']] == [t['pnl_rs'] for t in bs['conductor'].trades]


def test_same_contract_retains_owner_without_sale(tmp_path):
    _, bs, c = _two_tier(tmp_path)
    c.day = '2026-11-18'
    o = _opt()
    _enter(c, bs, 'F', T0, o)
    c.step(bs['conductor'], bs, _ctx(T0 + 1, [o]))
    paper.request_entry(bs['M'], _ctx(T0 + 300, [o]), o, 'test')
    c.step(bs['conductor'], bs, _ctx(T0 + 300, [o]))
    assert bs['conductor'].pos['src'] == 'F'
    assert not bs['conductor'].trades and 'takeover_wait' not in bs['conductor'].ctl


def test_quality_blocks_new_bad_features_and_preserves_frozen_evidence():
    rule = {'id': 'new', 'factor': 'regime=CHOP', 'op': '>=', 'line': .5, 'frozen': '2026-11-18'}
    assert feature_quality.problems(rule)
    assert feature_quality.problems(dict(rule, frozen='2026-11-16'))  # backdating cannot evade admission
    from apex.engine import rules
    assert not feature_quality.problems(rules.register_rules()['R-030'])
    assert len(feature_quality.policy()['blocked']) == 158


def _module(relative, name):
    path = Path(__file__).resolve().parents[1] / relative
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_nightly_standard_cannot_read_future_evidence(tmp_path, monkeypatch):
    mod = _module('research/conductor/standard_nightly.py', 'standard_test')
    paper_dir = tmp_path / 'paper'
    paper_dir.mkdir()
    for day in ('2026-11-17', '2026-11-18'):
        (paper_dir / f'{day}.json').write_text(json.dumps({'conductor': {'trades': []}}))
    seen = []
    monkeypatch.setattr(mod.score, 'score_all', lambda reg, books, declared: seen.extend(books) or [])
    path = mod.run('2026-11-17', tmp_path)
    report = json.loads(path.read_text())
    assert seen == ['2026-11-17'] and report['day'] == '2026-11-17'
    assert report['books']['conductor']['all']['tests']['7_forward_windows'][0] is False


def test_hazard_rejects_mismatched_archive_before_training(tmp_path):
    mod = _module('research/predict/nightly_hazard.py', 'hazard_test')
    source = tmp_path / 'origins.npz'
    source.write_bytes(b'corrupt archive')
    source.with_suffix('.manifest.json').write_text(json.dumps(dict(target_spec=mod.T.SPEC,
        feature_schema=mod.F.SCHEMA, sha256='wrong')))
    with pytest.raises(ValueError, match='hash mismatch'):
        mod.fit('2026-11-17', source, tmp_path / 'out')


def test_breakout_registered_only_as_shadow():
    from apex import config
    from apex.engine.conductor import active_entries, load_pool
    assert config.VARIANTS['ch_break']['twin'] is True
    assert all(m['book'] != 'ch_break' for m in active_entries(load_pool(), '2026-11-18', ''))


@pytest.mark.parametrize('mode', ['grid', 'pend,norefire', 'jit,norefire', 'pend,norefire,wp'])
def test_new_takeover_policy_matches_offline_simulator(mode):
    import os
    import subprocess
    import sys
    result = subprocess.run([sys.executable, str(Path(__file__).with_name('fuzz_twin.py')), '1', '100', mode],
                            env=dict(os.environ, APEX_FUZZ_DAY='2026-11-18'), capture_output=True, text=True, timeout=90)
    assert result.returncode == 0, result.stdout + result.stderr
    assert '0 day(s) differ' in result.stdout
