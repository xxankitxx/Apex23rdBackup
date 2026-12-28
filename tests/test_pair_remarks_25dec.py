"""25 Dec: the live pair's remarks say only what was just checked, in plain words, and at most one a minute; the verdict's
reasons are possible ones; the card knows how far each exit is; a flat account publishes what each book still needs."""
import re
from datetime import datetime
from types import SimpleNamespace

import pytest

from apex import config
from apex.engine import cmt_basket, cmt_pair, commentary as C, decision_commentary as dc
from apex.engine.voice import Voice
from tests.test_pair_engine_24dec import DAY, rig  # noqa: F401  (rig is the fixture)

T = {t.key.split(".", 1)[1]: t for t in cmt_pair.TEMPLATES}
JARGON = re.compile(r"\b(IV|vega|theta|delta|basis|basket|print|spot|premium|straddle|vol|skew|apex_edge|heavyweight|LTP)\b|σ|[a-z]_[a-z]", re.I)
FACTS = dict(eq_n=14, eq_breadth_with=6, eq_breadth_against=2, eq_with60=6, eq_breadth_chg60=0, spot_fav=5.0, best_pct=4.0,
             giveback_frac=0.2, giveback_pts=1.0, ret_pct=3.2, bid=103.0, ltp=103.2, spread_now=0.1, acct_up=True, acct_paid=100.0,
             quote_age=0.3, pair_left_s=1200.0, theta_rs_min=0.0, iv_share=0.1, eq_abs_sum=12.0, eq_big_bank_against=None)
CASES = {   # key: (facts that make it true, the sentence, facts that must silence it)
    "time_left": (dict(pair_left_s=299.0), "This trade is sold on time in 4 min 59 s.", dict(pair_left_s=301.0)),
    "old_price": (dict(quote_age=12.4), "The option's last price is 12 seconds old.", dict(quote_age=9.0)),
    "two_banks": (dict(eq_pair_flip_banks=True), "HDFC Bank and ICICI Bank have both turned against this trade within a minute.",
                  dict(eq_pair_flip_banks=False)),
    "stocks_against": (dict(eq_breadth_with=3, eq_breadth_against=9), "9 of 14 big stocks have moved against this trade since the buy.",
                       dict(eq_breadth_with=9, eq_breadth_against=8)),
    "fell_back": (dict(best_pct=11.0, giveback_frac=0.6, ret_pct=4.4),
                  "By the rule's price, the gain fell from +11 % to +4.4 %.", dict(best_pct=11.0, giveback_frac=0.4)),
    "gain_gone": (dict(best_pct=7.0, giveback_frac=2.08, ret_pct=-7.6),
                  "By the rule's price, the full gain (+7 %) is gone · now −7.6 %.", dict(best_pct=7.0, giveback_frac=0.99)),
    "option_lags": (dict(spot_fav=12.4, acct_up=False, bid=98.2), "Nifty has moved 12 points your way, but the option sells for 98.20, under the 100.00 paid.",
                    dict(spot_fav=12.4, acct_up=None)),
    "stocks_leaving": (dict(eq_breadth_with=5, eq_with60=9, eq_breadth_chg60=-4), "5 big stocks help this trade now; it was 9 a minute ago.",
                       dict(eq_with60=None, eq_breadth_chg60=None)),
    "nifty_against": (dict(spot_fav=-9.0), "Nifty has moved 9 points against this trade since the buy.", dict(spot_fav=-7.0)),
    "bank_against": (dict(eq_big_bank_against={"sym": "HDFCBANK", "help": -2.0}),
                     "HDFC Bank, one of the heaviest stocks in Nifty, has moved against this trade.", dict(eq_big_bank_against=None)),
    "best_now": (dict(best_pct=6.0, giveback_pts=0.0), "The option is at its best price since the buy.", dict(best_pct=6.0, giveback_pts=0.05)),
    "stocks_with": (dict(eq_breadth_with=11, eq_breadth_against=1), "11 of 14 big stocks have moved your way since the buy.",
                    dict(eq_breadth_with=11, eq_breadth_against=None)),
    "stocks_joining": (dict(eq_breadth_with=9, eq_with60=5, eq_breadth_chg60=4), "9 big stocks help this trade now; it was 5 a minute ago.",
                       dict(eq_breadth_chg60=2)),
    "dearer_options": (dict(iv_share=1.5), "Most of this gain is from options getting dearer, not from Nifty moving.",
                       dict(iv_share=1.5, acct_up=False)),
    "wide_gap": (dict(spread_now=1.4), "The gap between the buying and selling price is wide now: ₹1.40.", dict(spread_now=0.9)),
    "nifty_with": (dict(spot_fav=22.0), "Nifty has moved 22 points your way since the buy.", dict(spot_fav=22.0, acct_up=False)),
    "stocks_split": (dict(eq_breadth_with=6, eq_breadth_against=5), "The big stocks are split: 6 with this trade, 5 against.",
                     dict(eq_breadth_against=3)),
    "decay": (dict(theta_rs_min=-141.6), "If Nifty stands still, this trade loses about ₹142 a minute to time.", dict(theta_rs_min=0.0)),
    "quiet": (dict(eq_abs_sum=1.0, spot_fav=-1.0), "Nifty and the big stocks have hardly moved since the buy.", dict(eq_abs_sum=1.0, spot_fav=-6.0)),
}


def say(t, f):
    return t.pick(1, 0).format(**dict(f, **t.slots(f)))


def test_every_remark_has_a_case():
    assert set(CASES) == set(T)


@pytest.mark.parametrize("key", list(CASES))
def test_a_remark_is_said_only_when_it_is_true(key):
    yes, words, no = CASES[key]
    t, f = T[key], dict(FACTS, **yes)
    assert t.when(f) and say(t, f) == words
    assert not t.when(dict(FACTS, **no)) and not t.when({})                  # no facts, no remark
    assert not JARGON.search(words) and len(words.split()) <= 20, words


def test_no_remark_claims_a_gain_while_the_trade_is_down():
    down = dict(FACTS, acct_up=False, ret_pct=-6.0, bid=94.0, ltp=94.1, best_pct=7.0, giveback_frac=1.9, giveback_pts=13.0, spot_fav=15.0,
                iv_share=None, eq_breadth_with=11, eq_breadth_against=1)
    said = [say(t, down) for t in cmt_pair.TEMPLATES if t.when(down)]
    assert said and not [s for s in said if re.search(r"winning|profit|this gain|best price", s)], said
    every = " ".join(p for t in cmt_basket.TEMPLATES for p in t.phrasings)
    assert "in spite of it" not in every and "only thing on your side" not in every


def test_at_most_one_remark_a_minute(monkeypatch):
    c = C.Commentary("2026-12-24")
    c._pair_exits = ({}, [])
    t0 = datetime(2026, 12, 24, 11, 0).timestamp()
    f = dict(FACTS, trade_id=1, eq_breadth_with=3, eq_breadth_against=9, best_pct=11.0, giveback_frac=0.6, theta_rs_min=-100.0)
    said = []
    for s in range(600):                               # ten minutes with many remarks true all the time, warnings among them
        ctx = {"now_s": t0 + s, "now_dt": datetime.fromtimestamp(t0 + s)}
        n = c._n_today
        c._select(ctx, dict(f, hold_s=float(s)))
        if c._n_today > n:
            said.append((s, c.items[0]["key"]))
    gaps = [b[0] - a[0] for a, b in zip(said, said[1:])]
    assert 5 <= len(said) <= 10 and min(gaps) >= C.PAIR_GAP_S, said
    last = {}
    for s, k in said:                                  # and never the same one again within four minutes
        assert s - last.get(k, -999) >= 240
        last[k] = s


def test_the_verdicts_reasons_are_plain_words():
    """Every reason verdict_of can still give the pair (its trail, stop, regime and gap lines are not used there)."""
    base = dict(n_helping=3, n_hurting=1, top_helper="HDFC Bank", top_hurter="Infosys")
    cases = [dict(sync_against=0.55, z_for=-1.5), dict(best_pts=9.0, best_pct=7.0, giveback_frac=0.7), dict(best_pts=9.0, best_pct=7.0, giveback_frac=0.4),
             dict(sellers_q="REFILLING", sellers_o="REFILLING", prem_slope60=-0.1), dict(top_hurter_pts=-4.0, n_hurting=5), dict(iv_share=0.6),
             dict(sync_for=0.6, z_for=0.5), dict(sellers_q="PULLED"), dict(top_helper_pts=4.0), dict(spot_fav=6.0, spot_r60=2.0), {}]
    said = [C.verdict_of(dict(base, **c), 12.0)["reason"] for c in cases]
    assert len(set(said)) == len(cases) and not [s for s in said if JARGON.search(s) or re.search(r"\bpts\b|weight the other", s)], said


@pytest.mark.parametrize("gf, words", [(2.08, "all of the best gain (+7 %) is gone"), (1.0, "all of"), (0.61, "61 % of the best gain")])
def test_a_share_of_the_gain_is_never_over_100(gf, words):
    v = C.verdict_of(dict(best_pts=9.0, best_pct=7.0, giveback_frac=gf, giveback_pct=14.6), 12.0)
    assert v["reason"].startswith(words) and not re.search(r"[1-9]\d\d ?%", v["reason"])


@pytest.mark.parametrize("entry, high, trigger", [(136.65, 161.10, "161.25"), (136.80, 161.40, "161.43")])
def test_lock_commentary_uses_the_rule_entry_and_confirmed_state(entry, high, trigger):
    ctx = dict(now_s=400.0, now_dt=datetime(2026, 12, 28, 10, 30, 12))
    pos = dict(t_in=100.0, entry=entry, fill_entry=entry + .7, true_fill=True, src="spot_orb45", rr="CE")
    base = dict(FACTS, dir=1, entry=entry, best_pts=high-entry, best_pct=100*(high-entry)/entry,
                giveback_frac=.8, ret_pct=3.14, ltp=entry*1.0314)
    before = dict(pos)
    f = dict(base)
    exits = C.pair_facts(f, ctx, pos)
    line = say(T["fell_back"], f)
    verdict = C.pair_verdict(f, exits, 12.0)
    assert pos == before and verdict["level"] == "WATCH" and verdict["score"] == .8
    assert f"({trigger})" in " ".join(dc._pair_exit_words(ctx, pos, ctx["now_s"]))
    for text in (line, verdict["reason"]):
        assert f"lock unconfirmed (needs ₹{trigger})" in text and "+18 %" not in text
    assert "+3.14 %" in line
    if entry == 136.65:
        assert "+17.89 %" in line
    # Even an observed high above the threshold cannot stand in for confirmation.
    f.update(best_pct=21.0)
    C.pair_facts(f, ctx, pos)
    assert "lock unconfirmed" in say(T["fell_back"], f)
    C.pair_facts(f, ctx, dict(pos, lock_armed=True, lock_floor=148.50))
    assert "lock armed (floor ₹148.50)" in say(T["fell_back"], f)
    C.pair_facts(f, ctx, dict(pos, src="apex_edge"))
    assert "lock" not in say(T["fell_back"], f)


def test_rule_return_does_not_round_a_near_miss_to_the_lock_threshold():
    assert C.rule_pct(17.9999) == "under +18 %"
    assert C.rule_pct(18) == "+18 %"


def test_the_sellers_reason_names_the_reading_that_is_true():
    v = C.verdict_of(dict(sellers_q="REFILLING", sellers_o="DRAIN-FAST"), 12.0)
    assert v["reason"] == "sell orders on your option are falling fast"


def test_the_remark_at_the_sale():
    assert C.pair_review(dict(net_rs=-13464.2), "it hit its stop") == "Sold: it hit its stop. The account lost ₹13,464 after charges."
    assert C.pair_review(dict(net_rs=None), "its time was up").endswith("own result is not known.")


# ── the card knows how far each exit is ─────────────────────────────────────
def held(ltp, spot=25230.0, src="apex_edge", rr="PE", **pos):
    now = 1000.0
    p = dict(key="K", t_in=now - 60, src=src, exit_plan="source", entry=100.0, rr=rr, strike=25200.0, lots=1, expiry="2026-12-29", **pos)
    ctx = dict(by_key={"K": dict(key="K", bid=ltp - .05, ask=ltp + .05, ltp=ltp, age=0.2, delta=-0.5)}, spot=spot,
               now_dt=datetime(2026, 12, 24, 11, 9), now_s=now)
    v = Voice()
    v._hold(ctx, p, now)
    return v._hold(ctx, p, now + 11)


def test_the_pill_warns_before_the_stop_and_the_target():
    h = held(100.0)
    assert h["level"] == "HOLD" and {x["kind"]: x["away_px"] for x in h["exits"] if "away_px" in x} == {"TARGET": 20.0, "SL": 10.0}
    assert (held(93.0)["level"], held(93.0)["nearest"]) == ("NEAR", "SL")                   # 24 Dec 11:09: said HOLD, 3.46 from its stop
    assert (held(117.0)["level"], held(117.0)["nearest"]) == ("NEAR", "TARGET")


@pytest.mark.parametrize("rr, spot, away", [("CE", 25160.0, 9.5), ("PE", 25140.0, 10.5)])
def test_a_nifty_stop_is_measured_in_nifty_points(rr, spot, away):
    h = held(103.0, spot=spot, src="spot_orb45", rr=rr, orb={"stop": 25150.5})
    row = next(x for x in h["exits"] if x["kind"] == "SPOT_STOP")
    assert row["away_spot"] == away and "away_px" not in row
    assert h["nearest"] == "SL" if away * .5 > 13 else h["nearest"] == "SPOT_STOP"


def test_the_exit_list_is_in_plain_words():
    """25 Dec: "underlying stop", "trail arms here", "forced flat" said nothing to the owner. Same rows, same numbers."""
    row = lambda h: [(x["kind"], x["label"], x.get("px"), x.get("at")) for x in h["exits"]]
    orb = dict(src="spot_orb45", rr="CE", orb={"stop": 25150.5}, spot_in=25200.0, lv_ahead=[(25290.0, "x")])
    assert row(held(103.0, **orb)) == [
        ("SPOT_STOP", "stop on Nifty", 25150.5, None), ("SPOT_TARGET", "target on Nifty", 25290.0, None),
        ("SL", "premium stop -10 %", 90.0, None), ("LOCK_ARM", "profit lock starts here", 118.0, None),
        ("TIME", "sold at the latest", None, "15:00")]                       # the book sells at 15:00; the market shuts later
    assert ("LOCK", "profit lock", 112.0, None) in row(held(121.0, lock_armed=True, lock_floor=112.0, **orb))
    h = held(103.0)
    assert [x["label"] for x in h["exits"]] == ["premium target +20 %", "premium stop -10 %", "time limit", "sold at the latest"]
    assert h["exits"][2]["left_s"] == 1729


# ── what a flat account waits for ───────────────────────────────────────────
def need(rig, name, ctl=None, **over):
    """the published rows of one book: the real book and the real engine's step inputs, a few of them replaced."""
    book = rig.eng.books[name]
    if ctl:
        book.ctl.update(ctl)
    c = dict(rig.eng.ctx, **over)
    c["day"] = dict(rig.eng.ctx["day"], **over.get("day", {}))
    before = repr(book.ctl)
    row = (name,) + dc.pair_need(name, book, c)
    assert repr(book.ctl) == before and row[1:3] == dc.pair_waiting(name, book, c)
    return dc.pair_waits([row])


PB = dict(ok=True, hi=25300.0, lo=25200.0, t_hi=0.0, t_lo=0.0, d=1, ext_t=0.0, pbx=25290.0, rng=100.0, n=1, span=1)


def test_the_distance_to_the_pullback_zone(rig):
    row, = need(rig, "apex_edge", spot=25275.0, pb=PB)
    assert (row["src"], row["side"], row["points"], row["kind"], row["used"]) == ("apex_edge", "CE", 25.0, "zone", False)     # zone 25,222 to 25,250
    assert row["text"].startswith("Nifty rose 100 points")
    row, = need(rig, "apex_edge", spot=25225.0, pb=dict(PB, d=-1, pbx=25210.0))                                                    # zone 25,250 to 25,278
    assert (row["side"], row["points"]) == ("PE", 25.0)
    row, = need(rig, "apex_edge", spot=25297.0, pb=dict(PB, ext_t=rig.eng.ctx["now_s"] - 5))                                                        # still running
    assert (row["side"], row["points"], row["kind"]) == ("CE", 47.0, "zone")
    row, = need(rig, "apex_edge", spot=25230.0, pb=dict(PB, rng=44.0))
    assert (row["side"], row["points"], row["kind"]) == (None, 16.0, "move")
    row, = need(rig, "apex_edge", spot=25230.0, pb={})
    assert (row["side"], row["points"], row["kind"]) == (None, None, None)


def test_the_opening_range_needs_one_row_for_each_side(rig):
    day = dict(or_done=True, or_hi=25260.0, or_lo=25180.5)
    ce, pe = need(rig, "spot_orb45", spot=25230.0, day=day)
    assert (ce["side"], ce["points"], ce["used"], pe["side"], pe["points"], pe["used"]) == ("CE", 30.0, False, "PE", 49.5, False)
    ce, pe = need(rig, "spot_orb45", ctl={"orb_done": [-1]}, spot=25230.0, day=day)
    assert (ce["points"], ce["used"], pe["points"], pe["used"]) == (30.0, False, None, True)
    assert [r["used"] for r in need(rig, "spot_orb45", ctl={"orb_done": [1, -1]}, spot=25230.0, day=day)] == [True, True]
    row, = need(rig, "spot_orb45", now_dt=rig.eng.ctx["now_dt"].replace(hour=14, minute=50), spot=25230.0, day=day)
    assert row["state"] == "done" and row["points"] is None and "14:45" in row["text"]


def test_the_distances_agree_with_the_24_dec_record(rig):
    """research/ui30/agents/18.md, 24 Dec 10:45, worked out from the recorded prices: Nifty 25,328 after a fall of 77; the
    Pullback wants a put at 25,353 to 25,375 (25 points away); the Opening range has used its put, its call needs 25,493 (165)."""
    row, = need(rig, "apex_edge", spot=25328.0, pb=dict(PB, d=-1, hi=25392.0, lo=25315.0, pbx=25330.0, rng=77.0))
    assert (row["side"], row["points"]) == ("PE", 25.5) and "between 25,353.5 and 25,375" in row["text"]
    rows = need(rig, "spot_orb45", ctl={"orb_done": [-1]}, spot=25328.0, day=dict(or_done=True, or_hi=25493.0, or_lo=25400.0))
    assert dc.pair_next("spot_orb45", rows) == dict(side="CE", points=165.0, used="PE")


def test_an_expiry_day_gives_the_distance_to_each_edge_of_the_range(rig):
    ce, pe = need(rig, "apex_edge", w0=DAY, spot=25230.0, spot_hi=25240.0, spot_lo=25210.0)
    assert (ce["points"], pe["points"], ce["kind"]) == (10.0, 20.0, "break")


def test_an_expiry_day_pull_back_counts_down_to_the_point_that_buys(rig):
    """The book buys at retest_tol (2) points above the level it broke, so 2 points away must read 0, not 2."""
    p, now = config.VARIANTS["apex_edge"], rig.eng.ctx["now_s"]
    assert p["retest_tol"] == 2.0
    kw = dict(w0=DAY, spot_hi=25240.0, spot_lo=25210.0)
    broke = dict(d=1, L=25240.0, t=now - 10, ext=True, run=9.0)
    row, = need(rig, "apex_edge", ctl={"rt": broke}, spot=25247.0, **kw)
    assert (row["side"], row["points"], row["kind"], row["state"]) == ("CE", 5.0, "level", "near")
    fire, _, _ = dc._ask_book(rig.eng.books["apex_edge"], dict(rig.eng.ctx, spot=25242.0, **kw))
    assert fire                                                        # and at 2 points it does buy
    row, = need(rig, "apex_edge", ctl={"rt": dict(broke, ext=False, run=1.0)}, spot=25241.0, **kw)
    assert (row["side"], row["points"]) == ("CE", None)                # it must run on first: no distance yet


@pytest.mark.parametrize("spot, fires", [(25251.0, False), (25250.0, True), (25236.0, True)])
def test_no_points_left_on_a_normal_day_is_the_signal_itself(rig, spot, fires):
    """The page says "at a signal" at 0 points: the Pullback's rule buys as soon as Nifty is in the zone."""
    ctx = dict(rig.eng.ctx, spot=spot, pb=PB)
    assert dc._ask_book(rig.eng.books["apex_edge"], ctx)[0] is fires
    row, = need(rig, "apex_edge", spot=spot, pb=PB)
    assert row["points"] == (None if fires else 1.0) and row["state"] == "near"


def test_until_when_the_account_buys():
    pair = SimpleNamespace(members=[{"book": b} for b in config.PAIR_BOOKS])
    assert dc.pair_buys_until(pair, datetime(2026, 12, 24, 11, 0), "2026-12-29") == "14:45"
    assert dc.pair_buys_until(pair, datetime(2026, 12, 29, 11, 0), "2026-12-29") == "14:45"
    assert dc.pair_buys_until(SimpleNamespace(members=[]), datetime(2026, 12, 24)) is None and dc.pair_buys_until(pair, None) is None


def test_the_one_line_form_of_a_book():
    w = lambda side, points, kind, used=False: dict(src="a", side=side, points=points, kind=kind, used=used)
    assert dc.pair_next("a", [w("CE", 30.0, "level"), w("PE", 12.0, "level")]) == dict(side="PE", points=12.0, used=None)
    assert dc.pair_next("a", [w("CE", 30.0, "level"), w("PE", None, None, True)]) == dict(side="CE", points=30.0, used="PE")
    for rows in ([w(None, 16.0, "move")], [w("CE", 4.0, "break")], [w("CE", None, None, True), w("PE", None, None, True)], []):
        assert dc.pair_next("a", rows) == dict(side=None, points=None, used=None)      # not a distance to a signal


def test_the_engine_publishes_waits_and_the_end_of_buying(rig):
    eng = rig.eng
    eng.voice._last_i = None
    eng.voice.view(eng, dict(eng.ctx, spot=25230.0, day=dict(eng.ctx["day"], or_done=True, or_hi=25260.0, or_lo=25180.5)))
    v = eng.voice.v
    assert v["buys_until"] == "14:45" and {w["src"] for w in v["waits"]} == set(config.PAIR_BOOKS)
    assert [(w["side"], w["points"]) for w in v["waits"] if w["src"] == "spot_orb45"] == [("CE", 30.0), ("PE", 49.5)]
    row = next(b for b in v["books"] if b["book"] == "spot_orb45")
    assert (row["side"], row["points"], row["used"]) == ("CE", 30.0, None)
    assert set(v["waits"][0]) == {"src", "side", "kind", "state", "used", "text", "points"}
