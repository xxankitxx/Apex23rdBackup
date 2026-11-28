import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

b = d["adv_expand"]
trades = b["trades"]

print(f"adv_expand total trades recorded: {len(trades)}")

cap = 100000.0
admitted = []
refused = []

for i, t in enumerate(trades, 1):
    w = t.get("weather_trig") or {}
    vz = w.get("vwap_z")
    side = t.get("rr")
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = exit_ - entry
    
    # Symmetrical Pillar 1 adverse VWAP veto (vwap_z < -2.0 for both CE and PE)
    if vz is not None and float(vz) < -2.0:
        refused.append((i, t.get("time_in"), side, t.get("strike"), entry, exit_, t.get("pnl_rs"), float(vz)))
        continue
    
    # Sizing All-in Whole lots:
    lots = int(cap // (entry * 65))
    if lots > 0:
        qty = lots * 65
        pnl = qty * pts
        cap += pnl
        admitted.append((i, t.get("time_in"), side, t.get("strike"), lots, entry, exit_, pts, pnl, cap, t.get("reason")))

print("\n--- ADV_EXPAND WITH PILLAR 1 (VWAP DISPERSION VETO) ---")
print(f"{'#':<3} | {'Time':<8} | {'Side':<4} | {'Strike':<6} | {'Lots':<4} | {'Entry':<6} | {'Exit':<6} | {'Pts':<7} | {'PnL (Rs)':<11} | {'End Cap':<11} | {'Reason'}")
print("-" * 105)

w_cnt, l_cnt = 0, 0
tot_pnl = 0.0

for tr in admitted:
    idx, tin, side, k, lots, ent, ex, pts, pnl, c, rsn = tr
    tot_pnl += pnl
    if pnl > 0:
        w_cnt += 1
    else:
        l_cnt += 1
    print(f"{idx:02d} | {tin:<8} | {side:<4} | {k:<6} | {lots:<4} | {ent:>6.2f} | {ex:>6.2f} | {pts:>+6.2f} | Rs {pnl:>8,.2f} | Rs {c:>9,.2f} | {rsn[:25]}")

print("-" * 105)
print(f"Admitted: {len(admitted)} (Wins: {w_cnt}, Losses: {l_cnt}, Win Rate: {w_cnt/len(admitted)*100:.1f}%)")
print(f"Net P&L: Rs {tot_pnl:+,.2f} | Final Capital: Rs {cap:,.2f} (Return: {(cap/100000.0 - 1.0)*100:+.1f}%)")

print(f"\nRefused Call Trades: {len(refused)}")
print(f"Total Raw Loss of Refused Calls: Rs {sum(x[6] for x in refused):+,.2f}")
for r in refused:
    print(f"Trade {r[0]:02d} [{r[1]}] {r[2]} {r[3]} @ {r[4]:.2f} -> {r[5]:.2f} (Raw: Rs {r[6]:+,.2f}) vwap_z={r[7]:.2f}")
