"""s05: the thrust books (thr_sis, thr_hw), which trade only on the session before expiry (3 discovery sessions).
Ten prior-motivated scenario conditions, own-book table and account effect. Count of conditions: 12 per book."""
import common as C
from common import lab
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
df = lab.trades()

CONDS = {
    "c01 after 09:45": lambda w, t, trig, taken: w["mins_open"] >= 30,
    "c02 after 10:00": lambda w, t, trig, taken: w["mins_open"] >= 45,
    "c03 hour moved our way (dir60>0)": lambda w, t, trig, taken: w["dir60"] > 0,
    "c04 regime_with": lambda w, t, trig, taken: bool(w["regime_with"]),
    "c05 vwap_side_with": lambda w, t, trig, taken: bool(w["vwap_side_with"]),
    "c06 fut_buildup_with": lambda w, t, trig, taken: bool(w["fut_buildup_with"]),
    "c07 er_day >= 0.20": lambda w, t, trig, taken: w["er_day"] >= 0.20,
    "c08 account idle >= 30 min": lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= 30,
    "c09 account idle >= 60 min": lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= 60,
    "c10 book not on a losing streak (streak>-2)": lambda w, t, trig, taken: w["streak"] > -2,
    "c11 premium not already up 10% in 5 min": lambda w, t, trig, taken: w["prem_chg5_pct"] < 10,
    "c12 calls only": lambda w, t, trig, taken: t["rr"] == "CE",
    "c13 day move our way (day_move>0)": lambda w, t, trig, taken: w["day_move"] > 0,
    "c14 09:45-14:15": lambda w, t, trig, taken: 30 <= w["mins_open"] < 300,
}


def own_table(book):
    B = lab.books_by_day()
    rows = []
    for name, f in CONDS.items():
        n = wn = 0; s = 0.0; days = set(); miss = 0; per = {}
        for day in lab.DISCOVERY:
            for t in (B[day].get(book) or {}).get("trades") or []:
                w = t.get("weather_trig") or {}
                try:
                    ok = f(w, t, float(t.get("trigger_t") or t["t_in"]), [])     # own-book: no account history (idle = mins_open)
                except (KeyError, TypeError):
                    miss += 1
                    continue
                if ok:
                    n += 1; wn += t["ret_pct"] > 0; s += t["ret_pct"]; days.add(day)
                    per[day[5:]] = round(per.get(day[5:], 0.0) + t["ret_pct"], 0)
        rows.append({"cond": name, "taken": n, "win": wn, "sum": round(s, 1), "mean": round(s / n, 2) if n else None, "days": len(days), "missing": miss, "per_day": per})
    print(pd.DataFrame(rows).to_string(index=False))


for b in ["thr_sis", "thr_hw"]:
    g = df[df.book == b]
    print(f"\n=== {b}: own book, all {len(g)} trades, {int((g.ret_pct > 0).sum())} winners, sum {g.ret_pct.sum():+.1f}; by day "
          + str({d[5:]: round(v, 0) for d, v in g.groupby('day').ret_pct.sum().items()}))
    own_table(b)
    print("--- account: live pool +", b)
    C.acct(f"pool + {b} (no condition)", [b])
    for name, f in CONDS.items():
        C.acct(f"pool + {b} | {name}", [b], f)
print("\n--- both thrust books, a few of the above")
for name in ["c01 after 09:45", "c08 account idle >= 30 min", "c09 account idle >= 60 min", "c03 hour moved our way (dir60>0)", "c13 day move our way (day_move>0)"]:
    C.acct(f"pool + thr_sis, thr_hw | {name}", ["thr_sis", "thr_hw"], CONDS[name])
