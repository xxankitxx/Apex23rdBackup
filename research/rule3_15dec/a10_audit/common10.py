"""a10 audit: shared bits. Read-only on everything outside this folder."""
import os, sys, json, time
os.environ["APEX_PORT"] = "8990"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K = R.K
LOT, START = K.LOT, K.START
SIDE, EITHER = R.rest_rule(60, True), R.rest_rule(60, False)


def hm(s):
    return time.strftime("%H:%M:%S", time.gmtime(float(s) + 19800))


def mywalk(by, days, rate=0.0, cap_limit=None):
    """my own all-in money walk, written without looking at kit._walk's loop: whole lots of LOT, money carried."""
    money = START; n = lost = 0; peak = money; fall = 0.0; perday = {}
    for d in days:
        m0 = money
        for t in by.get(d) or []:
            e = float(t["entry"]); x = float(t["exit"])
            per_lot = e * LOT * (1.0 + rate)
            lots = int(money // per_lot)
            if cap_limit is not None:
                lots = min(lots, int(cap_limit // (e * LOT)))
            if lots < 1:
                continue
            q = lots * LOT
            money += q * (x - e) - rate * q * (e + x)
            n += 1; lost += (q * (x - e) - rate * q * (e + x)) <= 0.5 and round(q * (x - e) - rate * q * (e + x)) <= 0
            peak = max(peak, money); fall = min(fall, money / peak - 1.0)
        perday[d] = money / m0
    return {"end_rs": round(money), "trades": n, "lost": int(lost), "fall_pct": round(100 * fall, 1)}, perday


def tkey(t):
    return (t.get("src") or t.get("book"), round(float(t["t_in"]), 1))


def dump(name, obj):
    json.dump(obj, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, default=str)
