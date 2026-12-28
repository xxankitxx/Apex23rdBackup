"""Pressure rows in published frames must remain fresh through every grid edit."""
from apex import config
from apex.engine.levels import Pressure


def _reference(p, spot, n=10):
    if not p.oi or not spot or spot != spot:
        return []
    atm = round(spot / config.STRIKE_STEP) * config.STRIKE_STEP
    out = []
    for k in sorted(p.oi, key=float):
        kf = float(k)
        if abs(kf - atm) > n * config.STRIKE_STEP:
            continue
        v, v0 = p.oi[k], p.oi0.get(k, {})
        ce, pe = float(v.get("call", 0)), float(v.get("put", 0))
        out.append([kf, ce, pe, ce - float(v0.get("call", ce)), pe - float(v0.get("put", pe))])
    return out


def test_same_strikes_new_chain_new_baseline_and_nested_mutations():
    p = Pressure()
    p.oi = {"25100": {"call": 45}, "25150": {"put": 112}}
    prior = p.chain_view(25150)
    prior[0][1] = -5
    assert p.chain_view(25150) == _reference(p, 25150)
    p.oi["25100"]["call"] = 78
    p.oi0 = {"25100": {"call": 12}}
    assert p.chain_view(25150) == _reference(p, 25150)
    p.oi = {"25100": {"call": 44}, "25150": {"put": 112}}
    assert p.chain_view(25150) == _reference(p, 25150)
    p.oi0["25100"]["call"] = 99
    assert p.chain_view(25150) == _reference(p, 25150)


def test_strike_changes_same_length_duplicates_ties_and_edges():
    p = Pressure()
    p.oi = {str(k): {"call": k} for k in range(23000, 27000, 50)}
    for k in ("25100.0", "25100", "25000.00"):
        p.oi.pop(next(iter(p.oi)))
        p.oi[k] = {"put": 100}
        for spot in (None, 0, float("nan"), 25025, 25025.01, 25074.99, 25075, 25100):
            for width in (10, 1, 1, 0, -1, 5, 10):
                assert p.chain_view(spot, width) == _reference(p, spot, width)


def test_numeric_keys_and_new_order_rebuild():
    p = Pressure()
    p.oi = {"150": {"put": 30}, "150.0": {"call": 10}}
    before = p.chain_view(150)
    p.oi["150"] = p.oi.pop("150")
    assert p.chain_view(150) == before[::-1]
    p.oi = {150: {"call": 2}, 200: {"put": 29}}
    assert p.chain_view(150) == _reference(p, 150)
    assert p._display_grid is None
    p.oi.clear()
    assert p.chain_view(150) == []
