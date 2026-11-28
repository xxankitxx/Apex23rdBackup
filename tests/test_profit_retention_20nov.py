from types import SimpleNamespace

import numpy as np
import pytest

from apex.engine.council.c20_9y_pr5 import Strategy, profit_retention
from apex.engine.council import c20_9y


def test_giveback_triggers_after_smoothed_gain_without_peak_lookahead():
    state = {}
    for t in range(100):
        assert not profit_retention(state, 110, 110.5, 0, 100, t)
    assert not profit_retention(state, 105, 105.5, 0, 100, 100)
    assert any(profit_retention(state, 105, 105.5, 0, 100, t) for t in range(101, 160))


@pytest.mark.parametrize('bid,ask,age', [(120,121,6), (120,119,0), (float('nan'),121,0), (120,121,-1)])
def test_unusable_quotes_cannot_arm_or_sell(bid, ask, age):
    state = {}
    assert not profit_retention(state, bid, ask, age, 100, 0)
    assert state == {}


def test_duplicate_time_cannot_mature_smoothing():
    state = {}
    profit_retention(state, 110, 111, 0, 100, 1)
    before = state.copy()
    for _ in range(100):
        assert not profit_retention(state, 101, 102, 0, 100, 1)
    assert state == before


def test_gap_keeps_peak_but_does_not_hide_current_loss():
    state = {}
    profit_retention(state, 110, 111, 0, 100, 1)
    assert profit_retention(state, 95, 96, 0, 100, 10)
    assert state['pr_peak'] == 110
    assert state['pr_sb'] == 95


def test_under_arm_does_not_add_a_stop():
    state = {}
    profit_retention(state, 104, 105, 0, 100, 0)
    assert not profit_retention(state, 90, 91, 0, 100, 10)


def test_expiry_and_original_exits_take_precedence(monkeypatch):
    s = Strategy()
    d = SimpleNamespace(dte0=True)
    monkeypatch.setattr(c20_9y.Strategy, 'on_second', lambda *args: None)
    assert s.on_second(0, d, {'entry':100}) is None
    d.dte0 = False
    monkeypatch.setattr(c20_9y.Strategy, 'on_second', lambda *args: ('SELL','SL'))
    assert s.on_second(0, d, {'entry':100}) == ('SELL','SL')


def test_position_state_is_isolated(monkeypatch):
    s = Strategy()
    monkeypatch.setattr(c20_9y.Strategy, 'on_second', lambda *args: None)
    d = SimpleNamespace(dte0=False, bid=np.array([[110.],[100.]]),
                        ask=np.array([[111.],[101.]]), age=np.zeros((2,1)), T=np.array([0.,10.]))
    first = {'i_in':0, 'entry':100, 'j':0}
    assert s.on_second(0,d,first) is None
    second = {'i_in':1, 'entry':100, 'j':0}
    assert s.on_second(1,d,second) is None
    assert s._pr_state['pr_peak'] == 100
