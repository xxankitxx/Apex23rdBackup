"""Synthetic checks for the live publication warmup. No engine loop or market data."""
import builtins
from types import SimpleNamespace

import pytest

from apex import engine_main as em


@pytest.mark.parametrize("module", ["summit_net", "summit_odds", "trade_conviction"])
def test_first_publication_imports_are_warmed_and_retryable(monkeypatch, module):
    original = builtins.__import__

    def unavailable(name, globals=None, locals=None, fromlist=(), level=0):
        if level and name == "engine" and module in (fromlist or ()):
            raise ImportError(module)
        return original(name, globals, locals, fromlist, level)

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", unavailable)
        assert em._preload_tradecard() is False
    assert em._preload_tradecard() is True


def test_warmup_leaves_probability_reads_until_first_use(monkeypatch):
    from apex.engine import summit_odds, winchance
    reads = []
    for module in (summit_odds, winchance):
        monkeypatch.setattr(module, "load", lambda: reads.append("load") or {})
    assert em._preload_tradecard() is True
    assert reads == []

    monkeypatch.setattr(em.config, "SUMMIT_LIVE_PARALLEL", True)
    eng = em.Engine.__new__(em.Engine)
    eng.champion, eng.day, eng.ctx = em.conductor_mod.BOOK, "2026-12-22", {}
    assert eng._summit_odds({}, None, 0)["reason"] == "Reference model unavailable"
    assert reads == ["load"]


def test_display_hints_take_current_balance_and_quote_each_time():
    assert em._preload_tradecard() is True
    eng = em.Engine.__new__(em.Engine)
    eng.champion, eng.mode, eng.w0 = em.conductor_mod.BOOK, "live", "2026-12-29"
    eng.now_s, eng._fwd_t = 100, 97
    hints = {}
    eng.t = SimpleNamespace(set=hints.__setitem__)
    eng._safe = lambda name, func: func()
    champ = SimpleNamespace(capital=101.25, trades=[{"funded": {"balance": 99.5}}])
    pos = dict(strike=25000, rr="PE", key=f"NIFTY|OPT|{eng.w0}|25000|PE")
    state = dict(book={}, atm=25000, pos=pos)
    eng._display_hints(state, champ)
    assert state["book"] == dict(capital_exact=101.25, funded_cash=99.5)
    assert hints == dict(display_atm=97_025_000, display_held=100_050_001)

    eng.now_s += 1
    champ.trades[-1]["funded"]["missing"] = "quote"
    pos["unresolved"] = True
    eng._display_hints(state, champ)
    assert state["book"] == dict(capital_exact=101.25, funded_cash=None)
    assert hints == dict(display_atm=0, display_held=0)
