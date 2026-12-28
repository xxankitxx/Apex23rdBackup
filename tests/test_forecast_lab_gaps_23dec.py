"""23 Dec: the Forecast Lab learns only from live prices inside the session. Auction prints before 09:15 and frozen
quotes during an outage or on a holiday are shown at most, never learned from (21 Dec: one 28,195 print at 09:00:00 made
the day's ranges useless and the saved learning unloadable)."""
import json
from datetime import datetime

import numpy as np

from apex import config
from apex.forecast_lab import core as C
from apex.forecast_lab import live as L

OPEN = datetime(2026, 12, 21, 9, 15, 0, tzinfo=config.IST).timestamp()


def rows(n, start=OPEN, F=25700.0, seed=1, fage=0.2):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        F += rng.standard_normal()
        out.append(dict(t=start + i, fb=F - 0.5, fa=F + 0.5, fl=F, fv=1000.0 * i, fbq=500.0, faq=500.0, fage=fage))
    return out


def run(lab, rs):
    for r in rs:
        lab.step(r)
    return lab


def pre_open():
    """09:00:00 to 09:14:59: one limit-price auction print, then a crossed book with the last price standing."""
    return [dict(t=OPEN - 900 + i, fb=25880.0, fa=23239.0, fl=28195.0 if i == 0 else 25802.0, fv=0.0, fbq=1.0, faq=1.0,
                 fage=0.2) for i in range(900)]


def test_an_auction_print_before_the_open_changes_no_forecast():
    a, b = run(C.Lab(options=False), rows(1200)), run(C.Lab(options=False), pre_open() + rows(1200))
    assert a.vol == b.vol and a.hi == b.hi and a.lo == b.lo and a.n == b.n
    assert a.panel()["path"] == b.panel()["path"]
    assert json.dumps(C_clean(a)) == json.dumps(C_clean(b))
    five = next(x for x in b.panel()["path"] if x["h"] == 300)
    assert five["q90"] - five["q10"] < 150                                    # was thousands of points wide


def C_clean(lab):
    return json.loads(json.dumps(L.clean(lab.to_json()), default=L._plain))


def test_before_the_open_the_panel_shows_the_price_and_no_forecast():
    lab = run(C.Lab(options=False), pre_open()[-300:])
    p = lab.panel()
    assert p["ok"] and p["warm"] and p["F"] == 25802.0 and "path" not in p and p["hi"] is None
    assert not p["plain"]["rows"]
    json.dumps(p)


def test_a_frozen_quote_teaches_nothing_and_a_gap_is_not_a_move():
    live = rows(1500)
    lab = run(C.Lab(options=False), live)
    k0, z0, vol, n = lab.kappa.copy(), lab.z80.copy(), dict(lab.vol), lab.score["n"].copy()
    F = live[-1]["fl"]
    frozen = [dict(live[-1], t=live[-1]["t"] + 1 + i, fage=6.0 + i) for i in range(600)]
    run(lab, frozen)
    assert (lab.kappa == k0).all() and (lab.z80 == z0).all() and lab.vol == vol and (lab.score["n"] == n).all()
    p = lab.panel()
    assert p["stale"] and p["F"] == round(F, 2) and "path" not in p            # the old price stays on the screen
    run(lab, rows(5, start=frozen[-1]["t"] + 1, F=F + 80.0))                   # back, 80 points away
    assert lab.vol == vol                                                      # the jump over the gap is no 5-s move
    assert lab.F_at(live[-1]["t"]) == lab.fm[1499] and lab.F_at(frozen[300]["t"]) is None


def test_a_day_without_trading_leaves_the_learning_as_it_was():
    lab = run(C.Lab(options=False), rows(1500))
    before = C_clean(lab)
    day = datetime(2026, 12, 25, 9, 10, 0, tzinfo=config.IST).timestamp()      # a holiday, started by hand
    run(lab, [dict(rows(1)[0], t=day + i, fage=60000.0 + i) for i in range(3000)])
    after = C_clean(lab)
    for k in ("rls", "hedge", "hedge_n", "kappa", "z80", "scale", "alltime"):
        assert after[k] == before[k], k
    assert after["score"]["n"] == [0.0] * len(C.H)
