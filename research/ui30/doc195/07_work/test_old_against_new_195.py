"""Proof only, not for tests/: the shipped class and the corrected one side by side on random prices (conftest loads both)."""
from apex.engine import strike_levels as slm
from apex.engine import strike_levels_shipped as old
from test_strike_levels_195 import K, T, _walk


def test_old_fields_of_the_view_are_exactly_the_old_ones():
    """The photograph every order carries reads these five; they must not move by a hair."""
    for seed in (1, 2, 3):
        pr = {K: {"hi": 131.0, "lo": 101.5, "close": 118.25}}
        a, b = old.StrikeLevels("2026-12-24", pr), slm.StrikeLevels("2026-12-24", pr)
        for i, p in enumerate(_walk(seed)):
            t, hm = T + i, 555 + i // 60
            a.add(t, K, p, hm); b.add(t, K, p, hm)
            if i % 7 == 0:
                y = b.view(K, p, t)
                assert y.pop("or_so_far", False) is (hm < 570) and y == a.view(K, p, t)
        assert a.dump_day() == b.dump_day()                                   # tomorrow's prior levels too


def test_every_old_finished_break_is_kept():
    for seed in (4, 5, 6):
        a, b, ea, new = old.StrikeLevels("2026-12-24"), slm.StrikeLevels("2026-12-24"), [], {}
        for i, p in enumerate(_walk(seed)):
            ea += a.add(T + i, K, p, 555 + i // 60)
            for e in b.add(T + i, K, p, 555 + i // 60):
                new.setdefault((e["dir"], e["level"]), e)
        for e in ea:
            n = new[e["dir"], e["level"]]                                     # every old price and side is there, never later
            assert n["t"] <= e["t"]
            if not (e["label"].startswith("OR") and e["t"] < T + 900):
                assert e["label"] in n["names"] or n["t"] < e["t"]
