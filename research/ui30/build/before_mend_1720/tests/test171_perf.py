"""Offline display failure-path and calculation parity checks. No workers or market data."""
import ast
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest
from apex import engine_main as em
from apex.engine import indpanel, tradecard
from apex.engine.tradecard import leaders


@pytest.fixture
def panel(monkeypatch):
    pending, writes = [], []
    class Deferred:
        def __init__(self, target, **kw):
            self.fn = target
        def start(self):
            pending.append(self.fn)
    monkeypatch.setattr(em, 'threading', NS(Thread=Deferred, Lock=em.threading.Lock))
    monkeypatch.setattr(em, 'log', lambda *a: None)
    monkeypatch.setattr(em.Engine, '_summit_odds', lambda *a: None)
    monkeypatch.setattr(leaders, 'from_engine', lambda *a: [])
    monkeypatch.setattr(leaders, 'top_books', lambda *a: [])
    monkeypatch.setattr(tradecard, 'build', lambda v, tk, t, *a, **kw: {'key': t['key']})
    eng = em.Engine.__new__(em.Engine)
    eng.mode = 'live'
    eng.day = '2026-12-22'
    eng.now_dt = datetime(2026, 12, 22, 10)
    eng.champion = 'test'
    book = NS(pos=None, trades=[], name='test')
    eng.books = {'test': book}
    def feed(t, key='A', at=1):
        book.pos = dict(key=key, t_in=at, entry=5, src='book') if key else None
        eng._tradecard_feed(t, True)
    def write(path, data):
        writes.append(data.get('key'))
        return True
    monkeypatch.setattr(indpanel, 'write_json', write)
    return NS(eng=eng, feed=feed, write=write, writes=writes, pending=pending, flush=lambda:pending.pop(0)())


@pytest.mark.parametrize('queued', [False, True])
@pytest.mark.parametrize('fault', ['busy', 'exception'])
def test_held_failure_next_feed_retry_and_success_cadence(panel, monkeypatch, queued, fault):
    p = panel
    def reject(path, data):
        if not data.get('key'):
            return p.write(path, data)
        if fault == 'busy':
            return False
        raise OSError("unavailable")
    monkeypatch.setattr(indpanel, 'write_json', reject)
    if queued:
        p.feed(0, None)
    p.feed(1)
    p.flush()
    assert not p.eng._tc_busy
    monkeypatch.setattr(indpanel, 'write_json', p.write)
    p.feed(2)
    assert len(p.pending) == 1
    p.flush()
    assert p.writes[-1] == 'A|1'
    p.feed(6)
    assert not p.pending
    p.feed(7)
    assert len(p.pending) == 1
    p.flush()


def test_fault_message_cannot_strand_flat(panel, monkeypatch):
    p = panel
    class NoDisplay(Exception):
        def __repr__(self):
            raise ValueError('repr failed')
    def fail_once(path, data):
        if data.get('key'):
            raise NoDisplay()
        return p.write(path, data)
    monkeypatch.setattr(indpanel, 'write_json', fail_once)
    p.feed(1)
    p.feed(2, None)
    p.flush()
    assert not p.eng._tc_busy and p.writes == [None]


def test_bounded_handoff_then_rescan_latest(panel):
    p = panel
    p.feed(1)
    p.feed(2, None)
    deferred = p.eng._tc_next
    for i in range(3, 203):
        p.feed(i, 'B', i)
        assert p.eng._tc_next is deferred and len(p.pending) == 1
    p.flush()
    p.feed(203, 'B', 202)
    p.flush()
    assert p.writes == ['A|1', None, 'B|202']


def test_repeated_failure_never_spins_or_discards_later_success(panel, monkeypatch):
    p = panel
    failures = []
    def reject_held(path, data):
        if data.get('key'):
            failures.append(data['key'])
            return False
        return p.write(path, data)
    monkeypatch.setattr(indpanel, 'write_json', reject_held)
    for i in range(1, 9):
        p.feed(i)
        assert len(p.pending) == 1
        if i == 8:
            p.feed(9, None)
        p.flush()
        assert len(failures) == i and not p.pending and not p.eng._tc_busy
    p.feed(10, None)
    assert p.writes == [None] and not p.pending


def test_start_failure_releases_writer_and_allows_new_key(panel, monkeypatch):
    p = panel
    def fail_start(_):
        raise RuntimeError('start failed')
    with monkeypatch.context() as patch:
        patch.setattr(em.threading.Thread, 'start', fail_start)
        with pytest.raises(RuntimeError, match='start failed'):
            p.feed(1)
    assert not p.eng._tc_busy and p.eng._tc_writer is None
    p.feed(2, 'B', 2)
    p.flush()
    assert p.writes == ['B|2']


def test_stop_stage_order_and_timeout(panel, monkeypatch):
    e = panel.eng
    calls = []
    monkeypatch.setattr(em.config, 'SUMMIT_LIVE_PARALLEL', True)
    monkeypatch.setattr(em.paper, 'save_books', lambda *a, full: calls.append(('save', full)))
    monkeypatch.setattr(em.paper, 'save_status', lambda: {})
    e.t = NS(set=lambda *a: None)
    e._safe = lambda name, fn, default=None: fn()
    e._finish_checkpoints = lambda: calls.append('checkpoints')
    e._tc_writer = NS(join=lambda timeout: calls.append(('join', timeout)), is_alive=lambda: True)
    for name in ['eplog', 'watch', 'ideas', 'ledger']:
        setattr(e, name, NS(close=lambda name=name: calls.append(name)))
    e.day_is_over = lambda: False
    e._account_logs = lambda v: calls.append(('account', v))
    e.publish = lambda: calls.append('publish')
    e.stop_path()
    assert calls == [('save', True), 'checkpoints', ('join', 1), 'eplog', 'watch',
                     'ideas', 'ledger', ('account', False), 'publish']


def test_coherence_numeric_and_call_order():
    e = em.Engine.__new__(em.Engine)
    vals = [np.nextafter(.3, 0), .3, np.nan, np.inf, -0., .7, -.4]
    hs = [(i, 'CE' if i % 2 else 'PE', 0) for i in [5, 1, 0, 2, 4, 3, 6]]
    calls = []
    e.heroes = lambda: hs
    e.m = NS(ltp=None, change=lambda x, t: vals)
    def score(i, sign, m, v):
        assert m is e.m and v is vals
        calls.append((i, sign))
        return v[sign*i]
    e.flow = NS(run_score=score)
    expected = [(i, s if r == 'CE' else -s) for s in [1,-1] for i,r,_ in hs]
    ref = [float(np.mean([vals[s*i] >= .3 for i,s in batch]))
           for batch in [expected[:7], expected[7:]]]
    assert [x.hex() for x in e.coherence()] == [x.hex() for x in ref]
    assert calls == expected


def test_futures_return_single_read_and_numeric_parity():
    tree = ast.parse(Path(em.__file__).read_text(encoding='utf-8-sig'))
    expr, = [value for node in ast.walk(tree) if isinstance(node, ast.Dict)
             for key,value in zip(node.keys,node.values)
             if isinstance(key, ast.Constant) and key.value == 'fut_r60']
    code = compile(ast.Expression(expr), '<fut_r60>', 'eval')
    for fid in (None, 0):
        for v in np.array([0., -0., .12, -.3, np.inf, -np.inf, np.nan]):
            calls = []
            m = NS(ltp=None, change=lambda x,t: calls.append(t) or [v])
            result = eval(code, dict(np=np, self=NS(m=m), fid=fid))
            assert calls == ([] if fid is None else [60])
            if fid is None or not np.isfinite(v):
                assert result is None
            else:
                assert result.hex() == float(v).hex()


def test_optional_panel_import_can_retry(monkeypatch):
    import builtins
    from apex import engine_main

    original = builtins.__import__

    def blocked(name, globals=None, locals=None, fromlist=(), level=0):
        if level and name == "engine" and "tradecard" in (fromlist or ()):
            raise ImportError("missing optional dashboard panel")
        return original(name, globals, locals, fromlist, level)

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", blocked)
        assert engine_main._preload_tradecard() is False
    assert engine_main._preload_tradecard() is True

