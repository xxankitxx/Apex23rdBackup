"""docs/186 D1: a small backward step of the observer clock is a repeated look,
not a new session. Generated inputs only. No market connection or orders."""
from apex.option_swings import GAP, OptionSwings

EXP = "2026-12-29"
CE, PE = EXP+"|25000|CE", EXP+"|25000|PE"
PREV = {CE: (100., 1e6), PE: (100., 1e6)}


def price(i, key):
    """Put under yesterday's line from minute 37; the call bounces in minutes 60-64."""
    m = i//60
    if key == PE:
        return 105. if m < 37 else 95.
    if 60 <= m < 65:
        return {60: 102., 61: 100.5, 62: 99.5, 63: 101., 64: 103.}[m]
    return 104. if m == 65 else 105. if m > 65 else 102.


def tick(i, expiry=EXP):
    return {expiry+"|25000|"+rr: (str(j), price(i, EXP+"|25000|"+rr), 100., 10*(i+1))
            for j, rr in enumerate(("CE", "PE"))}


def feed(h, upto, back=None, step=1, start=0):
    view = None
    for i in range(start, upto):
        view = h.update(i+.4, EXP, 0, tick(i), PREV)
        if i == back:
            again = h.update(i-step+.4, EXP, 0, tick(i), PREV)
            if 0 < step <= GAP:
                assert again == view          # the current view, not a restart
    return view


def test_one_sample_one_second_early_keeps_the_days_candles():
    clean = feed(OptionSwings(), 66*60+1)
    for step in (1, GAP):
        h = OptionSwings()
        view = feed(h, 66*60+1, back=63*60+30, step=step)
        put = view["days"]["25000|PE"]
        assert put["stages"]["run"] == 29 and put["bars"] == 66
        assert view["days"] == clean["days"] and view["through"] == clean["through"]


def test_a_large_rewind_still_resets():
    h = OptionSwings()
    feed(h, 63*60+31)
    kept = h.days[PE]
    h.update(63*60+30-GAP-1+.4, EXP, 0, tick(63*60+30), PREV)
    assert h.days[PE] is not kept
    view = feed(h, 66*60+1, start=63*60+30-GAP)
    assert view["days"]["25000|PE"]["bars"] < 10


def test_a_new_session_date_still_resets():
    h = OptionSwings()
    feed(h, 66*60+1)
    kept = h.days[PE]
    later = "2027-01-05"
    # Same second of the clock one step back, on another expiry: not a repeated look.
    h.update(66*60-1+.4, later, 0, tick(66*60, later), None)
    assert PE not in h.days and h.day_key == (later, 0)
    assert h.days[later+"|25000|PE"] is not kept


def test_a_reconnect_one_second_back_is_not_swallowed():
    h = OptionSwings()
    feed(h, 66*60+1)
    h.update(66*60-1+.4, EXP, 1, tick(66*60), PREV)
    assert h.day_key == (EXP, 1)
