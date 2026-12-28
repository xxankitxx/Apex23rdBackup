"""The remarks of the live pair account (25 Dec 2026). Words only: nothing that decides a trade reads this file.

On 24 Dec the panel printed 1,281 remarks in four trades, one every 3 seconds, and "The trade is winning in spite of it"
13 times while the trade was down. This short list replaces the older wordings while the pair is live: plain words, one
sentence each, and every sentence says only what its own test has just checked. commentary._select shows at most one a
minute. The older content (cmt_entry, cmt_basket, cmt_hold) stays as it is for every other account.

Facts read: the "eq_" ones are cmt_basket's (the 14 big stocks since the buy, signed so that plus helps the trade); the
"acct_" and "pair_" ones are commentary.pair_facts'; the rest are commentary.build_facts'."""
from .commentary import Template, mins, rs

_FULL = {"HDFCBANK": "HDFC Bank", "ICICIBANK": "ICICI Bank"}
_FALLBACK = 0.5             # this share of the best gain gone is worth a remark
_MOVE = 8.0                 # Nifty points that are worth a remark


def _v(f, k, default=0.0):
    v = f.get(k)
    return default if v is None else v


def _decay(f):
    """Rupees a minute the held quantity loses to time while Nifty stands still. The engine's figure squeezes a whole calendar
    day into 375 trading minutes. That is about right while a night follows; on the option's last day no night is left, and 46
    recorded days (docs/195, agent 21) show it three to five times too large there. That day uses the calendar share, as
    cmt_hold and reach already do."""
    return _v(f, "theta_rs_min") * (375.0 / 1440.0 if f.get("zero_dte") else 1.0)


def _slots(f):
    bank = f.get("eq_big_bank_against")
    bank = bank if isinstance(bank, dict) else {}
    out = {"w": int(_v(f, "eq_breadth_with")), "a": int(_v(f, "eq_breadth_against")), "n": int(_v(f, "eq_n")),
           "w60": int(_v(f, "eq_with60")), "bank": _FULL.get(bank.get("sym"), bank.get("sym")),
           "move": f"{abs(_v(f, 'spot_fav')):.0f}", "paid": f"{_v(f, 'acct_paid'):.2f}", "bid_now": f"{_v(f, 'bid'):.2f}",
           "best": f"{_v(f, 'best_pct'):+.0f} %", "now_pct": f"{_v(f, 'ret_pct'):+.0f} %".replace("-", "−"),
           "decay": rs(abs(_decay(f))), "gap": f"{_v(f, 'spread_now'):.2f}", "age": f"{_v(f, 'quote_age'):.0f}",
           "left": mins(max(0.0, _v(f, "pair_left_s")))}
    return out


def _r(key, kind, tone, prio, when, text, cd=240.0, hold=20.0, once=False):
    return Template(key="pair." + key, kind=kind, tone=tone, prio=prio, when=when, phrasings=[text], cooldown_s=cd,
                    min_hold_s=hold, once=once, slots=_slots)


TEMPLATES = [
    _r("time_left", "time", "warning", 95, lambda f: f.get("pair_left_s") is not None and f["pair_left_s"] <= 300,
       "This trade is sold on time in {left}.", once=True),
    _r("old_price", "data", "warning", 92, lambda f: _v(f, "quote_age") >= 10,
       "The option's last price is {age} seconds old."),
    _r("two_banks", "basket", "warning", 90, lambda f: bool(f.get("eq_pair_flip_banks")),
       "HDFC Bank and ICICI Bank have both turned against this trade within a minute.", once=True),
    _r("stocks_against", "basket", "warning", 88,
       lambda f: _v(f, "eq_breadth_against") >= 8 and _v(f, "eq_breadth_against") > _v(f, "eq_breadth_with"),
       "{a} of {n} big stocks have moved against this trade since the buy."),
    _r("fell_back", "premium", "warning", 86,
       lambda f: _v(f, "best_pct") >= 5 and _FALLBACK <= _v(f, "giveback_frac") < 1,
       "The option has fallen back: best {best}, now {now_pct} by the rule's price."),
    _r("gain_gone", "premium", "warning", 86, lambda f: _v(f, "best_pct") >= 5 and _v(f, "giveback_frac") >= 1,
       "All of the best gain ({best}) is gone; the option is at {now_pct} by the rule's price."),
    _r("option_lags", "premium", "warning", 80, lambda f: _v(f, "spot_fav") >= _MOVE and f.get("acct_up") is False,
       "Nifty has moved {move} points your way, but the option sells for {bid_now}, under the {paid} paid."),
    _r("stocks_leaving", "basket", "warning", 78,
       lambda f: f.get("eq_with60") is not None and _v(f, "eq_breadth_chg60") <= -3,
       "{w} big stocks help this trade now; it was {w60} a minute ago.", hold=70),
    _r("nifty_against", "structure", "caution", 76, lambda f: _v(f, "spot_fav") <= -_MOVE,
       "Nifty has moved {move} points against this trade since the buy."),
    _r("bank_against", "basket", "caution", 70, lambda f: bool(f.get("eq_big_bank_against")),
       "{bank}, one of the heaviest stocks in Nifty, has moved against this trade."),
    _r("best_now", "premium", "confidence", 66,
       lambda f: _v(f, "best_pct") >= 3 and f.get("giveback_pts") is not None and f["giveback_pts"] <= 0,
       "The option is at its best price since the buy."),
    _r("stocks_with", "basket", "confidence", 64,
       lambda f: _v(f, "eq_breadth_with") >= 9 and _v(f, "eq_breadth_against", 99) <= 2,
       "{w} of {n} big stocks have moved your way since the buy."),
    _r("stocks_joining", "basket", "confidence", 62,
       lambda f: f.get("eq_with60") is not None and _v(f, "eq_breadth_chg60") >= 3,
       "{w} big stocks help this trade now; it was {w60} a minute ago.", hold=70),
    _r("dearer_options", "greeks", "caution", 60, lambda f: _v(f, "iv_share") >= 0.6 and f.get("acct_up") is True,
       "Most of this gain is from options getting dearer, not from Nifty moving.", cd=600),
    _r("wide_gap", "data", "caution", 58,
       lambda f: f.get("spread_now") is not None and _v(f, "ltp") > 0 and f["spread_now"] >= 0.01 * f["ltp"],
       "The gap between the buying and selling price is wide now: ₹{gap}."),
    _r("nifty_with", "structure", "confidence", 50, lambda f: _v(f, "spot_fav") >= _MOVE and f.get("acct_up") is True,
       "Nifty has moved {move} points your way since the buy."),
    _r("stocks_split", "basket", "information", 40,
       lambda f: _v(f, "eq_breadth_with") >= 4 and _v(f, "eq_breadth_against") >= 4,
       "The big stocks are split: {w} with this trade, {a} against."),
    _r("decay", "greeks", "information", 30, lambda f: _decay(f) <= -1,
       "If Nifty stands still, this trade loses about {decay} a minute to time.", cd=900, hold=120),
    _r("quiet", "basket", "information", 25,
       lambda f: f.get("eq_abs_sum") is not None and f["eq_abs_sum"] < 2 and f.get("spot_fav") is not None and abs(f["spot_fav"]) < 4,
       "Nifty and the big stocks have hardly moved since the buy.", hold=90),
]
