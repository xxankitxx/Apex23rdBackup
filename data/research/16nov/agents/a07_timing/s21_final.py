"""s21: every headline number of the report, re-run from the EXACT definitions given in the structured answer.
Nothing here depends on the other scripts' pickles: only lab and the two small helpers (tlib, s13's lead_refused)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
from s13_honour_veto import v1, lead_refused, LEAD
import numpy as np

base = lab.account()
print("BASELINE (the live account):"); sb = lab.summary(base, show=True)


def both(*admits):
    def admit(trig, m, t, taken, books):
        for a in admits:
            msg = a(trig, m, t, taken, books)
            if msg:
                return msg
        return None
    return admit


def window_only(book, lo=60, hi=255):
    """the photograph form: the extra book is taken only when lo <= w['mins_open'] < hi; pool books untouched."""
    return lab.photo_admit(lambda w, t, m: m["book"] != book or lo <= w["mins_open"] < hi)


def own(res, book):
    tr = [t for d in res for t in res[d]["trades"] if t["src"] == book]
    return len(tr), sum(1 for t in tr if t["pnl_rs"] > 0), len({d for d in res for t in res[d]["trades"] if t["src"] == book}), sum(float(t["ret_pct"]) for t in tr)


print("\n=== P1 arbitration: honour c20_9y's refusal ===")
r1 = lab.account(admit=v1()); lab.summary(r1, show=True); c1 = lab.compare(r1, base)
A = tlib.acct_table(base); B = lab.books_by_day()
mask = [(r.src != LEAD) and lead_refused(float(base[r.day]["trades"][r.i]["trigger_t"]), B[r.day]) for r in A.itertuples()]
print("   removed trades:", tlib.static_shuffle(A, mask, n_perm=20000))

print("\n=== P2 admit t28_fill behind the pool, 10:15-13:30 only ===")
r2 = lab.account(members=lab.LIVE_POOL + ["t28_fill"], admit=window_only("t28_fill")); lab.summary(r2, show=True); c2 = lab.compare(r2, base)
print("   t28_fill trades taken, winners, days, sum of their returns:", own(r2, "t28_fill"))
print("   last five sessions:", round(sum(r2[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1), "against", round(sum(base[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1))

print("\n=== P3 admit spot_pb45 behind the pool, 10:15-13:30 only ===")
r3 = lab.account(members=lab.LIVE_POOL + ["spot_pb45"], admit=window_only("spot_pb45")); lab.summary(r3, show=True); c3 = lab.compare(r3, base)
print("   spot_pb45 trades taken, winners, days, sum of their returns:", own(r3, "spot_pb45"))
print("   last five sessions:", round(sum(r3[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1))

print("\n=== P1 + P2 ===")
r12 = lab.account(members=lab.LIVE_POOL + ["t28_fill"], admit=both(v1(), window_only("t28_fill"))); lab.summary(r12, show=True); lab.compare(r12, base)
print("   last five sessions:", round(sum(r12[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1))
print("\n=== P1 + P2 + P3 (spot_pb45 ahead of t28_fill) ===")
r123 = lab.account(members=lab.LIVE_POOL + ["spot_pb45", "t28_fill"], admit=both(v1(), window_only("spot_pb45"), window_only("t28_fill"))); lab.summary(r123, show=True); lab.compare(r123, base)
print("   last five sessions:", round(sum(r123[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1))
print("   16 Nov trades:", [(t["src"], t["time_in"], t["rr"], round(float(t["ret_pct"]), 1)) for t in r123["2026-11-16"]["trades"]])

print("\n=== near-misses, with lab.veto_test on c20_9y's own trades (the official shuffle) and the account ===")
NM = {
    "N1 expiry day 13:30-14:30": lambda w: w["dte"] == 0 and 255 <= w["mins_open"] < 315,
    "N2 normal day, trade WITH the opening gap, gap not filled": lambda w: w["dte"] > 0 and w["gap_pts"] > 0 and w["gap_filled"] is False,
    "N3 no book closed a trade on this side for 600 s": lambda w: w.get("all_last_same_s") is not None and w["all_last_same_s"] > 600,
}
for nm, f in NM.items():
    print("--", nm)
    def mask_fn(row, f=f):
        w = {k[2:]: (None if (isinstance(v, float) and v != v) else v) for k, v in row.items() if k.startswith("w_")}
        if w.get("gap_filled") is not None:
            w["gap_filled"] = bool(w["gap_filled"])
        try:
            return bool(f(w))
        except (KeyError, TypeError):
            return False
    lab.veto_test(mask_fn, books=["c20_9y"])
    r = lab.account(admit=lab.photo_admit(lambda w, t, m, f=f: not f(w)))
    lab.compare(r, base)
print("-- N4 normal day, this side already lost today in the account (state of the account, not a photograph item)")
r = lab.account(admit=tlib.veto_admit(lambda x: x["dte"] is not None and x["dte"] > 0 and x["a_n_loss_same_side"] >= 1)); lab.compare(r, base)
print("-- N5 whipsaw pause (the shadow conductor_wp60): last two lost on opposite sides, 60 min")
r = lab.account(admit=tlib.veto_admit(lambda x: x["a_whip"] is True and x["a_since_last_exit_s"] is not None and x["a_since_last_exit_s"] < 3600)); lab.compare(r, base)
print("-- day stop: no entry after two losing trades")
r = lab.account(admit=tlib.veto_admit(lambda x: x["a_n_loss"] >= 2)); lab.summary(r, show=True); lab.compare(r, base)
print("-- one trade a day")
r = lab.account(admit=tlib.veto_admit(lambda x: x["a_n"] >= 1)); lab.compare(r, base)
