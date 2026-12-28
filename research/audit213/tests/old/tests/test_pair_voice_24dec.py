"""24 Dec: what the dashboard says while the pair account (Pullback first, Opening range second) is live: the voice card's
headline and commentary, and the remarks panel. Every state on the real PairConductor inside the whole engine; the words
of an account that is not the pair are unchanged."""
import re
from types import SimpleNamespace

import pytest

from apex import config
from apex.engine import commentary, decision_commentary as dc, paper
from tests.test_pair_engine_24dec import DAY, KEY, fire, rig  # noqa: F401  (rig is the fixture)

JARGON = re.compile(r"Summit|regime|Forecast Lab|Conductor|veto|trail|premium|admitted|eligible|pressure|refus|bid |delta|None|nan|"
                    r"apex_edge|spot_orb45", re.I)


def card(eng):
    v = eng.voice.v
    assert v and not eng._err_t, eng._err_t
    text = v["headline"] + " " + v["commentary"]
    assert not JARGON.search(text), text
    assert len(re.findall(r"[.](?= [A-Z]|$)", v["commentary"])) <= 4, v["commentary"]
    assert v["lines"] == []
    return v


def flat(rig, **over):
    """the card for the engine's own state with a few inputs replaced (the books are not touched)."""
    eng = rig.eng
    ctx = dict(eng.ctx, **over)
    eng.voice._last_i = None
    books = {k: dict(b.ctl) for k, b in eng.books.items() if k in config.PAIR_BOOKS}
    eng.voice.view(eng, ctx)
    assert books == {k: eng.books[k].ctl for k in books}            # asking a book what it waits for changes nothing
    return card(eng)


def pb(**kw):
    return dict(dict(ok=True, hi=25300.0, lo=25200.0, t_hi=0.0, t_lo=0.0, d=1, ext_t=0.0, pbx=25290.0, rng=100.0, n=1, span=1), **kw)


def test_flat_says_what_each_book_waits_for(rig):
    p = config.VARIANTS["apex_edge"]
    day = dict(rig.eng.ctx["day"], or_done=True, or_hi=25260.0, or_lo=25180.5, range_on=False)
    v = flat(rig, spot=25250.0, pb=pb(rng=42.0), day=day)
    assert v["mode"] == "WAITING" and v["headline"] == "No trade is open. Waiting for a signal."
    assert f"Pullback: waiting for Nifty to move {p['pb_min_range']:.0f} points within 45 minutes (now 42)." in v["commentary"]
    v = flat(rig, spot=25230.0, pb=pb(rng=42.0), day=day)
    assert "Opening range: looks to buy a call above 25,260 or a put below 25,180.5 (Nifty now 25,230)." in v["commentary"]
    day["or_hi"] = 25290.0
    v = flat(rig, spot=25280.0, pb=pb(), day=day)
    assert v["mode"] == "WAITING" and ("Pullback: Nifty rose 100 points; it looks to buy a call when Nifty comes back to between "
                                       "25,222 and 25,250 (now 25,280).") in v["commentary"]
    assert flat(rig, spot=25254.0, pb=pb(pbx=25254.0), day=day)["mode"] == "ARMED"
    v = flat(rig, spot=25280.0, pb=pb(d=-1, pbx=25290.0), day=day)
    assert "Nifty gave back too much of its last move; waiting for a new move" in v["commentary"]
    # 23 Dec review: "starts at 10:00" was also said after 10:00, on a day whose range was never recorded
    early = rig.eng.ctx["now_dt"].replace(hour=9, minute=40)
    assert "starts at 10:00" in flat(rig, spot=25230.0, now_dt=early, day=dict(day, or_done=False, or_late=False))["commentary"]
    assert "were not recorded today" in flat(rig, spot=25230.0, day=dict(day, or_done=False))["commentary"]
    assert "waiting for a fresh Nifty price" in flat(rig, spot=25230.0, spot_age=30.0, day=day)["commentary"]
    assert [b["book"] for b in v["books"]] == list(config.PAIR_BOOKS)
    rig.eng.books["spot_orb45"].ctl["orb_done"] = [1]
    v = flat(rig, spot=25230.0, pb=pb(rng=42.0), day=day)
    assert "Opening range: looks to buy a put below 25,180.5 (Nifty now 25,230); its call for today is used." in v["commentary"]
    rig.eng.books["spot_orb45"].ctl["orb_done"] = [1, -1]
    assert "Opening range: both of its trades for today are used." in flat(rig, spot=25230.0, day=day)["commentary"]


def test_flat_on_an_expiry_day_reads_the_books_other_rule(rig):
    day = dict(rig.eng.ctx["day"], or_done=True, or_hi=25260.0, or_lo=25180.5)
    kw = dict(w0=DAY, spot=25230.0, spot_hi=25240.0, spot_lo=25210.0, day=day)
    assert "Pullback: expiry day: waiting for Nifty to leave 25,210 to 25,240 (now 25,230)." in flat(rig, **kw)["commentary"]
    late = rig.eng.ctx["now_dt"].replace(hour=14, minute=50)
    v = flat(rig, **dict(kw, now_dt=late))
    assert v["mode"] == "STOOD_DOWN" and v["headline"] == "Done for today. No trade is open."


def test_flat_clock_and_pauses(rig):
    dt = rig.eng.ctx["now_dt"]
    v = flat(rig, now_dt=dt.replace(hour=14, minute=50))
    assert v["mode"] == "STOOD_DOWN" and "Pullback: no new trades after 14:45." in v["commentary"]
    v = flat(rig, now_dt=dt.replace(hour=9, minute=5))
    assert v["headline"] == "The market is not open yet." and "buys nothing before 09:25" in v["commentary"]
    assert "before 09:25" in flat(rig, now_dt=dt.replace(hour=9, minute=15))["headline"]
    assert "before 09:25" in flat(rig, now_dt=dt.replace(hour=9, minute=20))["headline"]
    v = flat(rig, now_dt=dt.replace(hour=15, minute=31))
    assert v["mode"] == "STOOD_DOWN" and v["commentary"] == "The account made no trade today."
    v = flat(rig, kill=True)
    assert v["mode"] == "PAUSED" and "kill switch" in v["headline"] and "waiting" not in v["commentary"]
    v = flat(rig, blackout={"on": True, "why": "x"})
    assert v["mode"] == "PAUSED" and "interrupted" in v["headline"]


def test_a_pullback_trade_from_signal_to_sale(rig):
    eng = rig.eng
    eng.champion = "conductor"                                      # as the launcher sets it: the account on the panel
    src = fire(eng, "apex_edge", "PULLBACK test")
    v = flat(rig)
    assert v["mode"] == "PENDING" and v["headline"] == "Buying the 25,200 call, from Pullback."
    assert f"within about {config.ENTRY_FILL_MAX_S:g} seconds, nothing is bought" in v["commentary"]
    rig.step(25240.0, 30)
    pos, p = eng.books["conductor"].pos, config.VARIANTS["apex_edge"]
    v = card(eng)
    assert v["mode"] == "HOLDING" and v["headline"] == f"Holding {pos['lots']} lots of the 25,200 call, from Pullback."
    say, h, e = v["commentary"], v["hold"], pos["entry"]
    assert "This is Pullback's trade, held for" in say
    assert dc._signed(h["acct_ret_pct"]) + " before charges" in say and dc._signed(h["ret_pct"]) + "." in say
    assert f"+{p['prem_tgt']:.0f} % ({e * (1 + p['prem_tgt'] / 100):.2f})" in say
    assert f"−{p['prem_stop']:.0f} % ({e * (1 - p['prem_stop'] / 100):.2f})" in say
    assert "after 29 minutes more, and never later than 15:00" in say and "Nifty" not in say
    # an old price, a gap and a missing price never read as a result now
    o = eng.ctx["by_key"][KEY]
    for over in (dict(by_key={KEY: dict(o, age=22.0)}), dict(by_key={}), dict(blackout={"on": True})):
        w = flat(rig, **over)["commentary"]
        assert "the result right now is not known" in w and "before charges" not in w, w
    # the remarks panel: the real clock, no Nifty stop for this book, nothing about a trail or a regime
    cm = eng.commentary
    assert cm.last_facts["flatten_hms"] == "15:00" and cm.last_facts["stop_spot"] is None
    assert cm.entry_card["grade"] is None and cm.verdict["level"] in commentary.LEVELS
    for x in [i["text"] for i in cm.items] + cm.entry_card["lines"]:
        assert not re.search(r"trail|regime|19 Oct|\bGrade\b", x), x
    # the rule has fired and the sale waits for its price
    src.pos["pending"] = eng.books["conductor"].pos["pending"] = {"reason": "TARGET (premium +20.4 %)", "since": eng.now_s}
    v = flat(rig)
    assert v["mode"] == "EXITING" and v["headline"].startswith("Selling the 25,200 call")
    assert "it reached its target" in v["commentary"] and "final result is not known yet" in v["commentary"]
    assert "It sells at the first" not in v["commentary"]
    src.pos.pop("pending")
    eng.books["conductor"].pos.pop("pending")
    eng.books["conductor"].pos["unresolved"] = eng.now_s
    assert "no longer shows this trade" in flat(rig)["commentary"]
    eng.books["conductor"].pos.pop("unresolved")
    paper.close_trade(src, eng.ctx, float(o["ltp"]), "TARGET (premium +20.4 %)", o)
    rig.step(25240.0, 11)
    v, t = card(eng), eng.books["conductor"].trades[-1]
    assert f"Last trade: Pullback, sold at {t['time_out'][:5]}, " in v["commentary"]
    assert f"₹{abs(t['net_rs']):,.0f} after charges; it reached its target." in v["commentary"]
    assert v["closed"]["net_rs"] == t["net_rs"]
    rc = eng.commentary.review_card
    assert rc["grade"] is None and rc["lines"][0].startswith("Pullback's trade, held") and "after charges" in rc["lines"][2]
    assert "it reached its target" in eng.commentary.review["text"]


def test_an_opening_range_trade_names_its_own_exits(rig):
    eng = rig.eng
    eng.books["spot_orb45"].ctl["orb_trade"] = {"d": 1, "stop": 25150.5, "or_hi": 25220.0, "or_lo": 25150.5}
    src = fire(eng, "spot_orb45", "ORB test")
    rig.step(25240.0, 30)
    p, e = config.VARIANTS["spot_orb45"], eng.books["conductor"].pos["entry"]
    for q in (src.pos, eng.books["conductor"].pos):
        q["lv_ahead"] = [[25300.0, "R1"]]
        q["target_spot"] = 25300.0
    say = flat(rig)["commentary"]
    assert "if Nifty reaches 25,300; if Nifty goes down to 25,150.5; " in say and say.count("15:00") == 1
    assert f"−{p['prem_hard_stop']:.0f} % ({e * (1 - p['prem_hard_stop'] / 100):.2f})" in say
    assert f"up {p['lock_pct']:g} % ({e * (1 + p['lock_pct'] / 100):.2f}), it also sells after a {p['lock_trail_pct']:g} % fall" in say
    eng.books["conductor"].pos.update(lock_armed=True, lock_floor=round(1.08 * e, 2))
    say = flat(rig)["commentary"]
    assert f"at {1.08 * e:.2f}, 10 % under its best price" in say and "it also sells" not in say


def test_a_fault_leaves_one_plain_line_and_the_step_carries_on(rig, monkeypatch):
    eng = rig.eng
    monkeypatch.setattr(dc, "_ask_book", lambda *a: 1 / 0)
    assert flat(rig)["commentary"].startswith("Pullback: what it is waiting for cannot be read right now.")
    monkeypatch.setattr(dc, "_pair_flat", lambda *a: 1 / 0)
    rig.step(25240.0, 11)
    assert eng.voice.v["headline"] == "No trade is open." and eng.voice.v["lines"] == []
    assert set(eng._err_t) == {"voice"}                             # logged, and only the card is affected
    monkeypatch.setattr(dc, "_pair_exit_words", lambda *a: 1 / 0)
    fire(eng, "apex_edge", "PULLBACK test")
    rig.step(25240.0, 30)
    assert eng.books["conductor"].pos and eng.voice.v["headline"] == "The account holds a trade from Pullback."
    assert dc.pair_plain(None)["mode"] == "OFF" and dc.pair_plain(object())["commentary"]


@pytest.mark.parametrize("reason, words", [
    ("STOP (premium -10.3 %)", "it hit its stop"), ("STOP (back through the opening range 25150.5)", "Nifty went back"),
    ("BOOK at R1 25500.0", "Nifty reached its level 25,500"), ("BOOK at R1 25500.0 (locked +18 % at 10:20:01)", "level 25,500"),
    ("LOCK (180.00 fell 10.0 % from best 200.00; armed +18 % at 10:20:01)", "the lock sold it"),
    ("TIME (max hold 30 min)", "its time was up"), ("TIME (15:00 book flatten)", "closing time"),
    ("RECOVERY source lost, fresh quote", "lost track"), ("SOMETHING new", "SOMETHING new"), (None, "no reason")])
def test_exit_reasons_in_plain_words(reason, words):
    assert words in dc.pair_reason(reason)


def test_the_pair_verdict_is_exit_soon_only_near_its_own_exits():
    f = {"dir": 1, "spot": 25230.0, "ltp": 100.0, "entry": 100.0, "min_to_flatten": 200.0, "best_pts": 30.0,
         "giveback_frac": 1.0, "best_pct": 30.0, "giveback_pct": 30.0}
    lv = [dict(kind="TARGET", px=120.0), dict(kind="SL", px=90.0)]
    assert commentary.verdict_of(dict(f, flatten_hms="15:00"), 12.0)["level"] == "EXIT-SOON"
    assert commentary.pair_verdict(f, ({}, lv), 12.0)["level"] == "WATCH"
    assert commentary.pair_verdict(dict(f, ltp=119.0), ({}, lv), 12.0)["level"] == "EXIT-SOON"
    assert commentary.pair_verdict(dict(f, ltp=91.0), ({}, lv), 12.0)["level"] == "EXIT-SOON"
    assert "sold on time" in commentary.pair_verdict(f, ({"clock_left_s": 60.0}, lv), 12.0)["reason"]


def test_remarks_of_the_pair_name_no_rule_it_does_not_have():
    # 25 Dec: the pair has a short list of its own; tests/test_pair_remarks_25dec.py checks each sentence against its facts
    from apex.engine import cmt_pair
    for t in cmt_pair.TEMPLATES:
        for p in t.phrasings:
            assert not re.search(r"trail|\bstop\b|regime|breakout|ref_|\brule\b|grade|veto", p.replace("the rule's price", ""), re.I), (t.key, p)
    assert len(commentary.all_templates(commentary.load_content())) > 200                      # the originals stand


def test_another_account_does_not_reach_the_pair_words(monkeypatch):
    from apex.engine.voice import Voice
    for n in ("pair_commentary", "pair_plain"):
        monkeypatch.setattr(dc, n, lambda *a, **k: 1 / 0)
    eng = SimpleNamespace(books={}, conductor=SimpleNamespace(policy="summit", members=[], name="conductor"), champion="conductor")
    v = Voice().view(eng, {"now_s": 1.0})
    assert v["headline"] == "The Conductor is not running." and v["commentary"] == dc.paragraph({k: x for k, x in v.items() if k != "commentary"})
    assert not commentary.pair_account(eng)


# ── 23 Dec, first review: two statements that could be false ────────────────
def test_no_trusted_nifty_price_is_never_waiting_for_a_signal():
    from datetime import datetime
    from types import SimpleNamespace
    from apex.engine import decision_commentary as D
    book = SimpleNamespace(pos=None, ctl={}, p=config.VARIANTS["spot_orb45"])
    ctx = {"now_dt": datetime(2026, 12, 24, 11, 30), "spot": None, "w0": "2026-12-29"}
    for name in ("apex_edge", "spot_orb45"):
        assert D.pair_waiting(name, book, ctx) == ("blind", f"{D.pair_name(name)}: no trusted Nifty price, so it cannot trade.")


@pytest.mark.parametrize("hh,mm,day,state", [
    (9, 40, {}, "waiting"), (10, 0, {}, "waiting"), (13, 0, {}, "off"), (9, 40, {"or_late": True}, "off")])
def test_an_opening_range_that_was_never_recorded_is_said(hh, mm, day, state):
    from datetime import datetime
    from apex.engine import decision_commentary as D
    got = D._opening_range_wait("opening range forming", {}, {"now_dt": datetime(2026, 12, 24, hh, mm), "day": day}, {})
    assert got[0] == state and ("not recorded" in got[1]) == (state == "off")


@pytest.mark.parametrize("age,old", [(0.2, False), (30.0, True), (None, False)])
def test_a_stop_held_back_by_an_old_nifty_price_is_said(monkeypatch, age, old):
    from apex.engine import decision_commentary as D
    monkeypatch.setattr(D, "_pair_exit_words", lambda *a: ["It sells at the first of these: x."])
    pos = {"src": "apex_edge", "t_in": 100.0, "lots": 9, "strike": 25350, "rr": "CE", "entry": 168.55}
    out = {"hold": {"ret_pct": -14.0}}
    said = " ".join(D._pair_holding(out, pos, {"spot_age": age, "fut_age": 0.1}, 400.0))
    assert ("no target or stop can sell" in said) == old and ("Only the clock" in out["headline"]) == old
