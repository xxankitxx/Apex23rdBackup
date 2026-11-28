"""s11: who owned the account's trades, and what the lead book c20_9y was doing when a SIBLING's trigger was copied.

The five pool books share one entry signal (c20_9x); each adds one thing of its own. c20_9y adds two ENTRY VETOES
(IV_RICH: implied vol 3.5 pts above its day median; OI_WALL: the biggest resisting open interest within 25 pts).
"First trigger wins" means that when c20_9y refuses an entry, the next sibling (which has no such veto) fires the
same second and the account copies it. This script measures that.
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
B = lab.books_by_day()
base = lab.account()
LEAD = "c20_9y"


def trig_of(t):
    return float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"])


def lead_state(day, trig, books=None, lead=LEAD):
    """what the lead book is doing at `trig`, from its own trades (only what is known at that second)."""
    tr = ((books or B[day]).get(lead) or {}).get("trades") or []
    holding = [x for x in tr if trig_of(x) < trig and float(x["t_out"]) > trig]
    same_tick = [x for x in tr if abs(trig_of(x) - trig) <= 1.0]
    closed = sorted([x for x in tr if float(x["t_out"]) <= trig], key=lambda x: x["t_out"])
    last = closed[-1] if closed else None
    return {"lead_holding": bool(holding), "lead_same_tick": bool(same_tick),
            "lead_since_exit_s": (trig - float(last["t_out"])) if last else None,
            "lead_last_ret": float(last["ret_pct"]) if last else None, "lead_last_side": tlib.side(last) if last else None,
            "lead_hold_side": tlib.side(holding[0]) if holding else None}


print("== account trades by owner ==")
rows = []
for day in sorted(base):
    for t in base[day]["trades"]:
        st = lead_state(day, float(t["trigger_t"]))
        x9 = [x for x in (B[day].get("c20_9x") or {}).get("trades", []) if abs(trig_of(x) - float(t["trigger_t"])) <= 1.0]
        rows.append(dict(day=day, expiry=day in lab.EXPIRY, time_in=t["time_in"], src=t["src"], rr=t["rr"], ret=float(t["ret_pct"]), pnl=float(t["pnl_rs"]),
                         c20_9x_same_tick=bool(x9), reason=t["reason"], **st))
O = pd.DataFrame(rows)
print(tlib.grp(O, "src").to_string())
print(tlib.grp(O, ["expiry", "src"]).to_string())
S = O[O.src != LEAD].copy()
print("\n== the account's trades copied from a sibling, and the lead book at that second ==")
print(S[["day", "time_in", "src", "rr", "ret", "pnl", "lead_holding", "lead_hold_side", "lead_same_tick", "lead_since_exit_s", "lead_last_ret", "lead_last_side", "c20_9x_same_tick", "reason"]].to_string())
S["case"] = np.where(S.lead_holding, "lead is in a trade", "lead is flat and silent")
print("\n", tlib.grp(S, "case").to_string())
print(tlib.grp(S, ["case", "src"]).to_string())
print(tlib.grp(S, ["case", "expiry"]).to_string())


# ── arbitration variants (counted: 9) ─────────────────────────────────────────────────────────────────────────────────
def silent_veto(lead=LEAD, max_since=None):
    """refuse a sibling's trigger when the lead book is flat and did not trigger this second (its silence is a veto)."""
    def admit(trig, m, t, taken, books):
        if m["book"] == lead:
            return None
        st = lead_state(None, trig, books=books, lead=lead)
        if st["lead_holding"] or st["lead_same_tick"]:
            return None
        if max_since is not None and (st["lead_since_exit_s"] is None or st["lead_since_exit_s"] > max_since):
            return None
        return "the lead book is flat and silent"
    return admit


print("\n== arbitration variants on the live account ==")
V = {}
V["A  pool = c20_9y alone"] = lab.account(members=["c20_9y"])
V["A2 pool without c20_9s"] = lab.account(members=["c20_9y", "c20_9v", "c20_9x", "c20_9t"])
V["A3 pool = c20_9y + c20_9t"] = lab.account(members=["c20_9y", "c20_9t"])
V["A4 pool = c20_9y + c20_9x"] = lab.account(members=["c20_9y", "c20_9x"])
V["A5 pool = c20_9y + c20_9v"] = lab.account(members=["c20_9y", "c20_9v"])
V["B  live pool, a sibling only while c20_9y is in a trade"] = lab.account(admit=silent_veto())
V["B2 the same, on expiry days only"] = lab.account(admit=lambda trig, m, t, taken, books: silent_veto()(trig, m, t, taken, books) if (t.get("weather_trig") or {}).get("dte") == 0 else None)
V["B3 the same, on normal days only"] = lab.account(admit=lambda trig, m, t, taken, books: silent_veto()(trig, m, t, taken, books) if (t.get("weather_trig") or {}).get("dte") != 0 else None)
V["C  pool = c20_9x alone (no veto at all)"] = lab.account(members=["c20_9x"])
for nm, r in V.items():
    tlib.show_cmp(nm, r, base, verbose=True)

print("\n== B in detail: what it refuses (rule_block log) and what the account then does ==")
rB = V["B  live pool, a sibling only while c20_9y is in a trade"]
for day in sorted(rB):
    blk = [e for e in rB[day]["log"] if e["event"] == "rule_block"]
    if not blk and base[day]["ret_day_pct"] == rB[day]["ret_day_pct"]:
        continue
    print(f"{day}: base {base[day]['ret_day_pct']:+.1f} -> {rB[day]['ret_day_pct']:+.1f}; refused triggers {len(blk)}; trades {base[day]['n']} -> {rB[day]['n']}")
    b0 = {(t['src'], t['time_in']): t for t in base[day]["trades"]}
    b1 = {(t['src'], t['time_in']): t for t in rB[day]["trades"]}
    for k in sorted(set(b0) - set(b1), key=lambda k: k[1]):
        print(f"      removed {k[1]} {k[0]} {b0[k]['rr']} {b0[k]['ret_pct']:+.1f} %")
    for k in sorted(set(b1) - set(b0), key=lambda k: k[1]):
        print(f"      added   {k[1]} {k[0]} {b1[k]['rr']} {b1[k]['ret_pct']:+.1f} %")

# static shuffle for B on the account table: the flat-and-silent sibling trades against random trades of the same days
A = tlib.acct_table(base)
mask = [(r.src != LEAD) and (not lead_state(r.day, float(base[r.day]["trades"][r.i]["trigger_t"]))["lead_holding"]) for r in A.itertuples()]
print("\nstatic shuffle, account table, 'sibling while the lead is flat and silent':", tlib.static_shuffle(A, mask, n_perm=20000))
mask2 = [(r.src != LEAD) for r in A.itertuples()]
print("static shuffle, account table, 'any sibling trade':", tlib.static_shuffle(A, mask2, n_perm=20000))
