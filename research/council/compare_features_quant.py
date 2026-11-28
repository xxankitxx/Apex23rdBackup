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
                # match by day, trigger_t or t_in
                tin = round(float(tr.get("t_in") or 0.0), 1)
                trigt = round(float(tr.get("trigger_t") or 0.0), 1)
                k = (day, tr.get("key"), tin)
                raw_trade_lookup[k] = tr
                k2 = (day, tr.get("key"), trigt)
                raw_trade_lookup[k2] = tr

losses = []
wins = []

for day, dres in quant_sim.items():
    for t in dres.get("trades", []):
        tin = round(float(t.get("t_in") or 0.0), 1)
        trigt = round(float(t.get("trigger_t") or 0.0), 1)
        raw = raw_trade_lookup.get((day, t.get("key"), tin)) or raw_trade_lookup.get((day, t.get("key"), trigt)) or t
        
        pnl = t.get("pnl_rs", 0.0)
        rec = {"day": day, "sim": t, "raw": raw}
        if pnl < 0:
            losses.append(rec)
        else:
            wins.append(rec)

print(f"Total Wins: {len(wins)}, Total Losses: {len(losses)}")

# Compare features between wins and losses
import numpy as np

def extract_features(item):
    raw = item["raw"]
    sim = item["sim"]
    w = raw.get("weather_trig") or {}
    edge = raw.get("edge_in") or {}
    sr = raw.get("sr_in") or {}
    pb = raw.get("pb") or {}
    sig = raw.get("signal") or {}
    adv = raw.get("advisors") or {}
    
    side = sim.get("rr") or raw.get("rr") or sim.get("side")
    room = sr.get("room_up_pct") if side == "CE" else sr.get("room_dn_pct")
    
    entry = float(sim.get("entry") or raw.get("entry") or 0.0)
    peak_pts = float(raw.get("peak_pts") or 0.0)
    peak_pct = (peak_pts / entry * 100.0) if entry > 0 else float(raw.get("gt_peak") or 0.0)
    
    return {
        "side": side,
        "entry": entry,
        "ret_pct": float(sim.get("ret_pct") or 0.0),
        "peak_pct": peak_pct,
        "peak_pts": peak_pts,
        "hold_s": float(sim.get("t_out") or 0.0) - float(sim.get("t_in") or 0.0),
        "room_pct": float(room) if room is not None else None,
        "imp_rng": float(edge.get("imp_rng") or pb.get("rng") or 0.0),
        "imp_f": float(edge.get("imp_f") or pb.get("f") or 0.0),
        "fut_ofi60": float(edge.get("fut_ofi60") or 0.0),
        "fut_tot_imb": float(edge.get("fut_tot_imb") or 0.0),
        "fut_micro": float(edge.get("fut_micro") or 0.0),
        "sigma15": float(sig.get("sigma15") or 0.0),
        "regime_ext": float(w.get("regime_ext_pct") or 0.0),
        "vwap_str": float(w.get("vwap_stretch_share") or 0.0),
        "mv300": float(w.get("mv300") or 0.0),
        "mv1200": float(w.get("mv1200") or 0.0),
        "book_veto": adv.get("book", {}).get("veto", False) if isinstance(adv.get("book"), dict) else False,
        "coherence_veto": adv.get("coherence", {}).get("veto", False) if isinstance(adv.get("coherence"), dict) else False,
        "gex_veto": adv.get("gex_room", {}).get("veto", False) if isinstance(adv.get("gex_room"), dict) else False,
        "why": raw.get("why", "")
    }

win_feats = [extract_features(w) for w in wins]
loss_feats = [extract_features(l) for l in losses]

print("\n=== NUMERICAL FEATURE COMPARISON (MEAN +/- STD) ===")
keys_num = ["peak_pct", "peak_pts", "hold_s", "room_pct", "imp_rng", "imp_f", "fut_ofi60", "fut_tot_imb", "fut_micro", "sigma15", "regime_ext", "vwap_str", "mv300", "mv1200"]

for k in keys_num:
    w_vals = [f[k] for f in win_feats if f[k] is not None and not np.isnan(f[k]) and f[k] != 0.0]
    l_vals = [f[k] for f in loss_feats if f[k] is not None and not np.isnan(f[k]) and f[k] != 0.0]
    w_mean = np.mean(w_vals) if w_vals else 0.0
    w_std = np.std(w_vals) if w_vals else 0.0
    l_mean = np.mean(l_vals) if l_vals else 0.0
    l_std = np.std(l_vals) if l_vals else 0.0
    print(f"{k:15s} | WINS (N={len(w_vals):2d}): {w_mean:7.2f} +/- {w_std:6.2f} | LOSSES (N={len(l_vals):2d}): {l_mean:7.2f} +/- {l_std:6.2f}")

print("\n=== ADVISOR VETO COMPARISON ===")
for vkey in ["book_veto", "coherence_veto", "gex_veto"]:
    w_v = sum(1 for f in win_feats if f[vkey])
    l_v = sum(1 for f in loss_feats if f[vkey])
    print(f"{vkey:15s} | WINS: {w_v}/{len(win_feats)} ({w_v/len(win_feats)*100:.1f}%) | LOSSES: {l_v}/{len(loss_feats)} ({l_v/len(loss_feats)*100:.1f}%)")
