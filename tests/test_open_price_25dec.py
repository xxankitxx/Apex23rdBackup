"""25 Dec 2026: the day's opening forward is a true option-pair price, never the index handed back while no pair quotes."""
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apex import config, engine_main, greeks  # noqa: E402
from apex.engine import council, paper  # noqa: E402
from apex.engine.council import noise_brk  # noqa: E402

DAY, W0 = "2026-12-23", "2026-12-29"
T0 = datetime(2026, 12, 23, 9, 15, tzinfo=config.IST)
INDEX, FWD = 25409.6, 25443.7                     # 23 Dec 09:15:00: the index, and the first true forward two seconds later


class _Eng:
    fwd, _fwd_t, _fwd_guess, greek, m = None, None, False, {}, None


def _ctx(sec):
    dt = T0 + timedelta(seconds=sec)
    return {"now_s": dt.timestamp(), "now_dt": dt, "w0": W0, "spot": INDEX, "fut": FWD, "options": [], "by_key": {},
            "blackout": {"on": False}}


def _band(tmp_path):
    b = {"prof": [0.002] * 375, "pc": 25426.89, "n_days": 14}
    p = tmp_path / "band.json"
    p.write_text(json.dumps({"days": {DAY: b}, "next": None}), encoding="utf-8")
    return str(p)


def _adapter(tmp_path, book):
    council._DAYS.clear()
    a = council.Adapter("noise_brk", DAY, W0)
    a.strat.BAND = _band(tmp_path)
    a.strat._pick = lambda *x: None                # the signal is what is tested, not the strike
    return a


def _run(a, eng, book, secs, price):
    for s in secs:
        c = _ctx(s)
        eng.fwd, eng._fwd_guess, eng._fwd_t = *price(s), c["now_s"]
        a.step(eng, book, c)


def test_the_index_is_never_taken_as_the_opening_forward(tmp_path):
    book, eng = paper.Book("noise_brk", config.VARIANTS["noise_brk"], DAY), _Eng()
    a = _adapter(tmp_path, book)
    _run(a, eng, book, range(0, 2), lambda s: (INDEX, True))
    assert not np.isfinite(a.D.fwd[:2]).any() and a.strat.nb_open is None        # nothing to compare with yet
    _run(a, eng, book, range(2, 10), lambda s: (FWD, False))
    assert a.strat.nb_open == FWD and a.D.fwd_fresh[2]
    _run(a, eng, book, range(10, 11), lambda s: (INDEX, True))                    # later in the day: the last true value stays
    assert a.D.fwd[10] == FWD and not a.D.fwd_fresh[10]


def test_a_restart_keeps_the_open_and_the_side(tmp_path):
    book, eng = paper.Book("noise_brk", config.VARIANTS["noise_brk"], DAY), _Eng()
    a = _adapter(tmp_path, book)
    _run(a, eng, book, range(0, 420), lambda s: (FWD if s < 330 else FWD + 100.0, False))
    assert a.strat.nb_state == 1 and [x[1] for x in a.strat.nb_log] == ["CE"]
    book2 = paper.Book.from_json(json.loads(json.dumps(book.to_json())))
    b = _adapter(tmp_path, book2)
    _run(b, eng, book2, range(9000, 9200), lambda s: (FWD + 100.0, False))
    assert b.strat.nb_open == FWD and b.strat.nb_state == 1 and b.strat.nb_log == []       # no second buy of the same break


def test_a_first_start_after_the_open_does_not_invent_an_open(tmp_path):
    book, eng = paper.Book("noise_brk", config.VARIANTS["noise_brk"], DAY), _Eng()
    a = _adapter(tmp_path, book)
    _run(a, eng, book, range(9000, 9200), lambda s: (FWD, False))
    assert a.strat.nb_open is None and a.strat.nb_log == [] and "not seen" in a.strat.nb_why


def test_the_engine_marks_a_forward_no_pair_priced():
    from tests import test_wp2
    rig = test_wp2.Rig("op25", "2026-10-21")
    rig.warm()
    live = engine_main.Engine(rig.t, rig.blob, "live")
    live.load_registry()
    e = rig.eng if getattr(rig.eng, "fwd", None) else live
    real = greeks.synthetic_forward
    try:
        greeks.synthetic_forward = lambda k, c, p, fallback: fallback
        e.compute_greeks(25010.0, 25060.0)
        assert e._fwd_guess is True and e.fwd == 25010.0
        greeks.synthetic_forward = lambda k, c, p, fallback: fallback + 47.5
        e.compute_greeks(25010.0, 25060.0)
        assert e._fwd_guess is False
    finally:
        greeks.synthetic_forward = real
