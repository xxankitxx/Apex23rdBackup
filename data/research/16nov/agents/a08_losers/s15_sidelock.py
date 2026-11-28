"""s15: the side lock on NORMAL days (the engine's shadow policy 'sidelock', conductor_sl, registered 13 Nov as R20):
refuse a trigger on side s (CE / PE) when today's last SIDE_N closed c20-family trades on s number at least SIDE_MIN
and the losers outnumber the winners. Which account trades it removes, a shuffle test, neighbours of its two numbers,
and a simpler version that reads only the account's own closed trades."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
from apex.engine import conductor as cond

pd.set_option("display.width", 260)
POOL = lab.LIVE_POOL
base = lab.account()
TAPE = cond.SIDE_TAPE_BOOKS


def side(t):
    return str(t.get("key") or "").rsplit("|", 1)[-1]


def sidelock(n_last=12, n_min=3, normal_only=True, own=False):
    def admit(trig, m, t, taken, books):
        if normal_only and (t.get("weather_trig") or {}).get("dte") == 0:
            return None
        sd = side(t)
        rows = []
        if own:
            rows = [(float(x["t_out"]), 1 if x["pnl_rs"] > 0 else 0) for x in taken if float(x["t_out"]) <= trig and side(x) == sd]
        else:
            for name in TAPE:
                for x in ((books.get(name) or {}).get("trades") or []):
                    if x.get("t_out") is not None and float(x["t_out"]) <= trig and side(x) == sd:
                        rows.append((float(x["t_out"]), 1 if (x.get("pnl_rs") or 0) > 0 else 0))
        rows.sort()
        last = [w for _, w in rows[-n_last:]]
        if len(last) >= n_min and len(last) - sum(last) > sum(last):
            return f"side lock {sd}: {sum(last)} won, {len(last) - sum(last)} lost"
        return None
    return admit


def key(t):
    return (round(t["t_in"]), t["key"])


rows = []
keep = {}
for name, a in (("family tape, last 12, min 3 (= the engine's rule), normal days", sidelock(12, 3)),
                ("last 12, min 2", sidelock(12, 2)), ("last 12, min 4", sidelock(12, 4)), ("last 12, min 5", sidelock(12, 5)),
                ("last 6, min 3", sidelock(6, 3)), ("last 20, min 3", sidelock(20, 3)),
                ("account's own trades only, min 1", sidelock(12, 1, own=True)), ("account's own trades only, min 2", sidelock(12, 2, own=True))):
    r = lab.account(admit=a)
    keep[name] = r
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    rows.append({"side lock on normal days": name, "sum": s["sum_pct"], "normal": s["normal_sum"], "trades": s["trades"], "win": s["winners"], "lose": s["losers"],
                 "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"],
                 "by_day": " ".join(f"{k[5:]}:{v:+.0f}" for k, v in c["by_day"].items() if abs(v) > 0.05)})
    print(rows[-1], flush=True)
print()
print(pd.DataFrame(rows).to_string(index=False))

new = keep["family tape, last 12, min 3 (= the engine's rule), normal days"]
print("\n--- account trades that differ under the engine's side lock on normal days ---")
gone = set()
for day in lab.DISCOVERY:
    a = {key(t): t for t in base[day]["trades"]}
    b = {key(t): t for t in new[day]["trades"]}
    for k in sorted(set(a) | set(b)):
        ta, tb = a.get(k), b.get(k)
        if ta and not tb:
            gone.add((day, k[0]))
            why = [e["why"] for e in new[day]["log"] if e["event"] == "rule_block" and abs(e["t"] - ta["trigger_t"]) < 1.5]
            print(f"  {day} {ta['time_in']} {ta['rr']} REFUSED: {ta['src']} {ta['ret_pct']:+.1f} ({(ta['reason'] or '').replace('COUNCIL ', '')})  {why[0] if why else ''}")
        elif tb and not ta:
            print(f"  {day} {tb['time_in']} {tb['rr']} NEW: {tb['src']} {tb['ret_pct']:+.1f}")
print("\nshuffle test of the refused trades against the account's own trades (same number at random inside each day):")
lab.veto_test(lambda r: (r["day"], round(r["t_in"])) in gone, books=["conductor"])
