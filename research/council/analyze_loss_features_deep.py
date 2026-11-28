import sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

all_trades = []
for day in sorted(days_books):
    rec = quant_sim[day]
    for t in rec["trades"]:
        t["_day"] = day
        all_trades.append(t)

wins = [t for t in all_trades if t["pnl_rs"] > 0]
losses = [t for t in all_trades if t["pnl_rs"] < 0]

def extract_features(t):
    w = t.get("why", "")
    # Parse impulse if present
    imp_pts = None
    m = re.search(r"(\d+)-pt impulse", w)
    if m: imp_pts = float(m.group(1))
    
    # Parse spot hold / pullback
    held_pts = None
    m_h = re.search(r"held \(\+?(-?\d+\.?\d*) pts\)", w)
    if m_h: held_pts = float(m_h.group(1))

    # Parse time
    tin = t.get("time_in", "00:00:00")
    hm = int(tin[:2]) * 60 + int(tin[3:5])

    # Entry price
    px = float(t.get("entry", 0.0))

    return {
        "imp_pts": imp_pts,
        "held_pts": held_pts,
        "hm": hm,
        "px": px,
        "src": t["src"],
        "side": cond._side_of(t)
    }

win_feats = [extract_features(t) for t in wins]
loss_feats = [extract_features(t) for t in losses]

# Compare impulse points
w_imps = [f["imp_pts"] for f in win_feats if f["imp_pts"] is not None]
l_imps = [f["imp_pts"] for f in loss_feats if f["imp_pts"] is not None]
if w_imps and l_imps:
    print(f"Impulse Pts: Wins avg={sum(w_imps)/len(w_imps):.1f} (n={len(w_imps)}) | Losses avg={sum(l_imps)/len(l_imps):.1f} (n={len(l_imps)})")

# Compare held points
w_held = [f["held_pts"] for f in win_feats if f["held_pts"] is not None]
l_held = [f["held_pts"] for f in loss_feats if f["held_pts"] is not None]
if w_held and l_held:
    print(f"Held Pts: Wins avg={sum(w_held)/len(w_held):.1f} (n={len(w_held)}) | Losses avg={sum(l_held)/len(l_held):.1f} (n={len(l_held)})")

# Compare entry option price
w_px = [f["px"] for f in win_feats]
l_px = [f["px"] for f in loss_feats]
print(f"Option Entry Px: Wins avg={sum(w_px)/len(w_px):.1f} (median={sorted(w_px)[len(w_px)//2]:.1f}) | Losses avg={sum(l_px)/len(l_px):.1f} (median={sorted(l_px)[len(l_px)//2]:.1f})")

# Check time distributions: trades entering in 09:45-10:05 and 14:10-15:00
def is_danger_zone(f):
    # 09:45 to 10:05 (morning counter-rotation) OR >= 14:00 (afternoon theta burn)
    return (9*60+45 <= f["hm"] < 10*60+5) or (f["hm"] >= 14*60)

danger_wins = sum(1 for f in win_feats if is_danger_zone(f))
danger_losses = sum(1 for f in loss_feats if is_danger_zone(f))
print(f"\nDanger Zones (09:45-10:05 & >=14:00):")
print(f"  Wins: {danger_wins}/{len(win_feats)} ({danger_wins/len(win_feats)*100:.1f}%)")
print(f"  Losses: {danger_losses}/{len(loss_feats)} ({danger_losses/len(loss_feats)*100:.1f}%)")
