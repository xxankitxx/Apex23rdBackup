import json
from pathlib import Path

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

trades = d["conductor"]["trades"]

print(f"Total raw Conductor trades on 23 Nov: {len(trades)}")

# Sequential simulation under Pillar 1 (Extreme VWAP Dispersion Gate):
# When side == "CE" and vwap_z < -2.0, refuse the trade.
# Capital resets to 100,000; all-in whole lots sizing.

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
    
    # Check Pillar 1:
    is_refused = False
    refusal_reason = ""
    if side == "CE" and vz is not None and float(vz) < -2.0:
        is_refused = True
        refusal_reason = f"Extreme VWAP Dispersion (vwap_z={float(vz):.2f} < -2.0)"
    
    if is_refused:
        refused.append((i, t.get("time_in"), t.get("src"), side, t.get("strike"), entry, exit_, t.get("pnl_rs"), refusal_reason))
    else:
        # Trade is admitted! Calculate all-in whole lots with current capital:
        lot_size = 65
        lots = int(cap // (entry * lot_size))
        qty = lots * lot_size
        cost = qty * entry
        if lots > 0:
            pnl_rs = qty * pts
            cap += pnl_rs
            admitted.append((i, t.get("time_in"), t.get("src"), side, t.get("strike"), lots, entry, exit_, pts, pnl_rs, cap))
        else:
            # Insufficient capital
            pass

print("\n--- ADMITTED TRADES UNDER PILLAR 1 (SEQUENTIAL COMPOUNDING) ---")
print(f"{'#':<3} | {'Time':<8} | {'Src':<10} | {'Side':<4} | {'Strike':<6} | {'Lots':<4} | {'Entry':<6} | {'Exit':<6} | {'Pts':<7} | {'PnL (Rs)':<11} | {'End Capital'}")
print("-" * 95)
tot_pts = 0.0
tot_pnl = 0.0
wins = 0
losses = 0

for tr in admitted:
    idx, tin, src, side, k, lots, ent, ex, pts, pnl, c = tr
    tot_pts += pts
    tot_pnl += pnl
    if pnl > 0:
        wins += 1
    else:
        losses += 1
    print(f"{idx:02d} | {tin:<8} | {src:<10} | {side:<4} | {k:<6} | {lots:<4} | {ent:>6.2f} | {ex:>6.2f} | {pts:>+6.2f} | Rs {pnl:>8,.2f} | Rs {c:>9,.2f}")

print("-" * 95)
print(f"Total Admitted Trades: {len(admitted)} (Wins: {wins}, Losses: {losses}, Win Rate: {wins/len(admitted)*100:.1f}%)")
print(f"Total P&L Points: {tot_pts:+.2f}")
print(f"Total Net P&L (Rs): Rs {tot_pnl:+,.2f}")
print(f"Ending Capital: Rs {cap:,.2f} (Return: {(cap/100000.0 - 1.0)*100:+.1f}%)")

print(f"\n--- REFUSED TRADES (VETOED BY PILLAR 1) ---")
print(f"Total Refused Trades: {len(refused)}")
refused_pnl_raw = sum(x[7] for x in refused)
print(f"Total Raw P&L of Refused Trades: Rs {refused_pnl_raw:+,.2f}")
for r in refused:
    print(f"Trade {r[0]:02d} [{r[1]}] {r[2]} {r[3]} {r[4]} @ {r[5]:.2f} -> {r[6]:.2f} (Raw PnL: Rs {r[7]:+,.2f}) | {r[8]}")
