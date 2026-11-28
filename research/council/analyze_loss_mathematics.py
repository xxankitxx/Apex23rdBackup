import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

raw_trade_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                key = (day, bname, round(float(tr.get("t_in") or 0.0), 1))
                raw_trade_lookup[key] = tr

all_trades = []
for day, dres in quant_sim.items():
    for t in dres.get("trades", []):
        t_copy = dict(t)
        t_copy["day"] = day
        all_trades.append(t_copy)

print(f"Total simulated trades taken: {len(all_trades)}")
losses = []
wins = []

for t in all_trades:
    day = t["day"]
    bname = t.get("src") or t.get("book")
    t_in = round(float(t.get("t_in") or 0.0), 1)
    raw = raw_trade_lookup.get((day, bname, t_in), {})
    
    pnl = t.get("pnl_rs", 0.0)
    pnl_pct = t.get("ret_pct", 0.0)
    peak = raw.get("gt_peak", 0.0)
    w = raw.get("weather_trig") or {}
    adv = raw.get("advisors") or {}
    
    rec = {
        "day": day,
        "book": bname,
        "side": t.get("rr") or t.get("side"),
        "entry": t.get("entry"),
        "exit": t.get("exit"),
        "pnl_rs": pnl,
        "pnl_pct": pnl_pct,
        "peak": peak,
        "exit_reason": t.get("reason") or raw.get("exit_reason"),
        "why": t.get("why", ""),
        "weather": w,
        "adv": adv,
        "dur_s": float(t.get("t_out") or 0.0) - float(t.get("t_in") or 0.0),
        "raw": raw
    }
    if pnl < 0:
        losses.append(rec)
    else:
        wins.append(rec)

print(f"Wins: {len(wins)}, Losses: {len(losses)}")

# Distribution of peak gains among losses
peaks = [l["peak"] for l in losses]
print("\n--- LOSS PEAK GAIN DISTRIBUTION ---")
for thresh in [0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]:
    cnt = sum(1 for p in peaks if p >= thresh)
    print(f"  Reached >= +{thresh:.1f}%: {cnt} / {len(losses)} ({cnt/len(losses)*100:.1f}%)")

# Weather metrics
print("\n--- WEATHER / EXTENSION AT ENTRY ---")
loss_reg_ext = [float(l["weather"].get("regime_ext_pct", 0)) for l in losses if l["weather"].get("regime_ext_pct")]
win_reg_ext = [float(w["weather"].get("regime_ext_pct", 0)) for w in wins if w["weather"].get("regime_ext_pct")]
if loss_reg_ext:
    print(f"Losses avg regime_ext_pct: {sum(loss_reg_ext)/len(loss_reg_ext):.1f}% (N={len(loss_reg_ext)})")
if win_reg_ext:
    print(f"Wins avg regime_ext_pct: {sum(win_reg_ext)/len(win_reg_ext):.1f}% (N={len(win_reg_ext)})")

loss_vwap_str = [float(l["weather"].get("vwap_stretch_share", 0)) for l in losses if l["weather"].get("vwap_stretch_share")]
win_vwap_str = [float(w["weather"].get("vwap_stretch_share", 0)) for w in wins if w["weather"].get("vwap_stretch_share")]
if loss_vwap_str:
    print(f"Losses avg vwap_stretch_share: {sum(loss_vwap_str)/len(loss_vwap_str):.2f} (N={len(loss_vwap_str)})")
if win_vwap_str:
    print(f"Wins avg vwap_stretch_share: {sum(win_vwap_str)/len(win_vwap_str):.2f} (N={len(win_vwap_str)})")

loss_mv300 = [float(l["weather"].get("mv300", 0)) for l in losses if l["weather"].get("mv300")]
win_mv300 = [float(w["weather"].get("mv300", 0)) for w in wins if w["weather"].get("mv300")]
if loss_mv300:
    print(f"Losses avg mv300: {sum(loss_mv300)/len(loss_mv300):.1f} pts (N={len(loss_mv300)})")
if win_mv300:
    print(f"Wins avg mv300: {sum(win_mv300)/len(win_mv300):.1f} pts (N={len(win_mv300)})")

loss_mv1200 = [float(l["weather"].get("mv1200", 0)) for l in losses if l["weather"].get("mv1200")]
win_mv1200 = [float(w["weather"].get("mv1200", 0)) for w in wins if w["weather"].get("mv1200")]
if loss_mv1200:
    print(f"Losses avg mv1200: {sum(loss_mv1200)/len(loss_mv1200):.1f} pts (N={len(loss_mv1200)})")
if win_mv1200:
    print(f"Wins avg mv1200: {sum(win_mv1200)/len(win_mv1200):.1f} pts (N={len(win_mv1200)})")

# Advisors metrics: fut_micro, opt_micro, room
print("\n--- ADVISORS / ORDER BOOK MICROSTRUCTURE ---")
loss_fut = [float(l["adv"].get("fut_micro", 0)) for l in losses if "fut_micro" in l["adv"]]
win_fut = [float(w["adv"].get("fut_micro", 0)) for w in wins if "fut_micro" in w["adv"]]
if loss_fut:
    print(f"Losses avg fut_micro: {sum(loss_fut)/len(loss_fut):.3f} (N={len(loss_fut)})")
if win_fut:
    print(f"Wins avg fut_micro: {sum(win_fut)/len(win_fut):.3f} (N={len(win_fut)})")

loss_opt = [float(l["adv"].get("opt_micro", 0)) for l in losses if "opt_micro" in l["adv"]]
win_opt = [float(w["adv"].get("opt_micro", 0)) for w in wins if "opt_micro" in w["adv"]]
if loss_opt:
    print(f"Losses avg opt_micro: {sum(loss_opt)/len(loss_opt):.3f} (N={len(loss_opt)})")
if win_opt:
    print(f"Wins avg opt_micro: {sum(win_opt)/len(win_opt):.3f} (N={len(win_opt)})")

# Trade duration
print("\n--- TRADE DURATION ---")
print(f"Losses avg duration: {sum(l['dur_s'] for l in losses)/len(losses):.1f}s")
print(f"Wins avg duration: {sum(w['dur_s'] for w in wins)/len(wins):.1f}s")

# Exit reasons for losses
print("\n--- LOSS EXIT REASONS ---")
reasons = {}
for l in losses:
    r = l["exit_reason"] or "UNKNOWN"
    reasons[r] = reasons.get(r, 0) + 1
for r, c in sorted(reasons.items(), key=lambda x: -x[1]):
    print(f"  {r}: {c} ({c/len(losses)*100:.1f}%)")
