"""s13: the arbitration fix 'honour the lead book's refusal' and what is left of the clock findings once it is in.

V1  refuse a sibling's trigger (c20_9s / 9v / 9x / 9t) when c20_9y is flat, did not trigger in that second, and the
    family's base signal (c20_9x) DID trigger in that second: c20_9y saw the same entry and refused it (IV_RICH or
    OI_WALL), or was still in its own pause. A c20_9t entry that nobody else fires (its own re-entry) is kept.
    In the engine this is: no pool entry in a second in which c20_9y logged a veto (Strategy.y_vetoes).
Variants counted in the report: V1, V1 expiry only, V1 normal only, V1 from 6 Nov (the days AFTER c20_9y's vetoes
were written on 4 Nov: the only out-of-sample days for those vetoes).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib, conds
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
LEAD, BASE = "c20_9y", "c20_9x"


def trig_of(t):
    return float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"])


def lead_refused(trig, books):
    """True when c20_9y is flat and silent in this second while c20_9x fires (known at the trigger)."""
    tr = (books.get(LEAD) or {}).get("trades") or []
    for x in tr:
        tg = trig_of(x)
        if abs(tg - trig) <= 1.0 or (tg < trig and float(x["t_out"]) > trig):
            return False
    return any(abs(trig_of(x) - trig) <= 1.0 for x in (books.get(BASE) or {}).get("trades") or [])


def v1(scope=None):
    def admit(trig, m, t, taken, books):
        if m["book"] == LEAD:
            return None
        if scope is not None and not scope(t):
            return None
        return "c20_9y refused this entry" if lead_refused(trig, books) else None
    return admit


if __name__ == "__main__":
    base = lab.account()
    dte = lambda t: (t.get("weather_trig") or {}).get("dte")
    R = {"V1 honour the lead's refusal (all days)": lab.account(admit=v1()),
         "V1 on expiry days only": lab.account(admit=v1(lambda t: dte(t) == 0)),
         "V1 on normal days only": lab.account(admit=v1(lambda t: dte(t) != 0))}
    for nm, r in R.items():
        tlib.show_cmp(nm, r, base, verbose=True)
    r1 = R["V1 honour the lead's refusal (all days)"]
    lab.summary(r1, show=True)
    print("\n-- lab.compare, V1 against the live account --")
    lab.compare(r1, base)
    print("\n-- what V1 removes and adds, day by day --")
    rem = []
    for day in sorted(r1):
        b0 = {(t['src'], t['time_in']): t for t in base[day]["trades"]}
        b1 = {(t['src'], t['time_in']): t for t in r1[day]["trades"]}
        if set(b0) == set(b1):
            continue
        print(f"{day}: {base[day]['ret_day_pct']:+.1f} -> {r1[day]['ret_day_pct']:+.1f}")
        for k in sorted(set(b0) - set(b1), key=lambda k: k[1]):
            print(f"      removed {k[1]} {k[0]} {b0[k]['rr']} {float(b0[k]['ret_pct']):+.1f} %  {b0[k]['reason']}")
            rem.append((day, float(b0[k]["ret_pct"])))
        for k in sorted(set(b1) - set(b0), key=lambda k: k[1]):
            print(f"      added   {k[1]} {k[0]} {b1[k]['rr']} {float(b1[k]['ret_pct']):+.1f} %  {b1[k]['reason']}")
    print(f"removed: {len(rem)} trades on {len({d for d, _ in rem})} days, winners {sum(1 for _, v in rem if v > 0)}, losers {sum(1 for _, v in rem if v <= 0)}, sum {sum(v for _, v in rem):+.1f} %")
    A = tlib.acct_table(base)
    B = lab.books_by_day()
    mask = [(r.src != LEAD) and lead_refused(float(base[r.day]["trades"][r.i]["trigger_t"]), B[r.day]) for r in A.itertuples()]
    print("static shuffle (same number blocked at random inside each day, 20,000 times):", tlib.static_shuffle(A, mask, n_perm=20000))
    early = [m and d <= "2026-11-04" for m, d in zip(mask, A.day)]; late = [m and d > "2026-11-04" for m, d in zip(mask, A.day)]
    print("  on the days the vetoes were WRITTEN on (19 Oct - 4 Nov):", tlib.static_shuffle(A, early, n_perm=5000))
    print("  on the days AFTER they were written (6 - 16 Nov):       ", tlib.static_shuffle(A, late, n_perm=5000))
    post = [d for d in lab.DISCOVERY if d > "2026-11-04"]
    print("account on the days after 4 Nov only:", {d: (base[d]["ret_day_pct"], r1[d]["ret_day_pct"]) for d in post})
    print(f"   sum live {sum(base[d]['ret_day_pct'] for d in post):+.1f}  V1 {sum(r1[d]['ret_day_pct'] for d in post):+.1f}")

    # ── what is left of the clock / sequence findings once V1 is in (the same conditions, V1 account as the base) ──────
    print("\n== the best in-sample conditions of the scan, re-scored ON TOP of V1 ==")
    C = conds.all_conditions()
    names = ["clock: 13:30-14:30 | expiry", "clock: 14:00-14:30 | expiry", "clock: from 13:30 on | expiry",
             "all books: no trade on this side closed for 600 s | all days", "seq: whipsaw (last two lost, opposite sides, within 60 min) | all days",
             "seq: this side already lost today (>=1) | normal", "gap: with the gap and it is not filled | normal", "gap: with a gap of 20+ pts | normal",
             "gap: trade WITH the opening gap (gap_pts > 0) | normal"]
    A1 = tlib.acct_table(r1); X1 = tlib.x_rows(A1)
    for nm in names:
        fn = C[nm]
        both = lambda trig, m, t, taken, books, fn=fn: (v1()(trig, m, t, taken, books) or tlib.veto_admit(fn)(trig, m, t, taken, books))
        new = lab.account(admit=both)
        st = tlib.static_shuffle(A1, [fn(x) for x in X1], n_perm=5000)
        s, c = tlib.show_cmp(nm[:58], new, r1)
        print(f"      on V1's own trades the condition marks {st['n']} ({st['win']}W/{st['lose']}L, {st['days']} days, sum {st['sum']:+.1f}), shuffle p {st['p']:.4f}")
