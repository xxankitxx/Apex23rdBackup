import sys, os, re, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from datetime import datetime
from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

print("Loading 25 sessions of diary data...")
days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

# Run master conductor simulation under regime policy
sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

# Build raw trade lookup
raw_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                tin = round(float(tr.get("t_in") or 0.0), 1)
                trigt = round(float(tr.get("trigger_t") or 0.0), 1)
                raw_lookup[(day, tr.get("key"), tin)] = tr
                raw_lookup[(day, tr.get("key"), trigt)] = tr

dataset = []

for day in sorted(sim):
    dres = sim[day]
    for idx, t in enumerate(dres.get("trades", [])):
        tin = round(float(t.get("t_in") or 0.0), 1)
        trigt = round(float(t.get("trigger_t") or 0.0), 1)
        raw = raw_lookup.get((day, t.get("key"), tin)) or raw_lookup.get((day, t.get("key"), trigt)) or t
        
        entry = float(raw.get("entry") or t.get("entry") or 0.0)
        peak_pts = float(raw.get("peak_pts") or 0.0)
        
        # Calculate maximum favorable excursion (peak gain %)
        if entry > 0 and peak_pts > 0:
            peak_pct = (peak_pts / entry) * 100.0
        elif raw.get("gt_peak") is not None:
            peak_pct = float(raw.get("gt_peak"))
        elif raw.get("best_prem") and entry > 0:
            peak_pct = (float(raw["best_prem"]) / entry - 1.0) * 100.0
        else:
            peak_pct = max(0.0, float(t.get("ret_pct") or 0.0))
            
        final_ret = float(t.get("ret_pct") or 0.0)
        
        # Binary target flags
        hit_10 = int(peak_pct >= 10.0)
        hit_20 = int(peak_pct >= 20.0)
        hit_30 = int(peak_pct >= 30.0)
        
        # Categorical outcome
        if peak_pct < 4.5 and final_ret < 0:
            category = "LOSER"
        elif peak_pct < 10.0:
            category = "SMALL_WINNER"
        elif peak_pct < 20.0:
            category = "MEDIUM_WINNER"
        else:
            category = "BIG_WINNER"
            
        # Extract features available STRICTLY AT ENTRY
        w = raw.get("weather_trig") or {}
        edge = raw.get("edge_in") or {}
        sr = raw.get("sr_in") or {}
        sig = raw.get("signal") or {}
        pb = raw.get("pb") or {}
        adv = raw.get("advisors") or {}
        
        side = t.get("rr") or raw.get("rr") or ("CE" if "CE" in str(t.get("key")) else "PE")
        room_pct = sr.get("room_up_pct") if side == "CE" else sr.get("room_dn_pct")
        if room_pct is None:
            room_pct = 5.0 # median imputation
            
        expiry = raw.get("expiry") or t.get("key", "").split("|")[2] if "|" in str(t.get("key")) else day
        is_expiry_day = int(expiry == day)
        
        rec = {
            "day": day,
            "trade_id": f"{day}_{idx+1}_{t.get('src')}",
            "book": t.get("src"),
            "side": side,
            "key": t.get("key"),
            "entry_px": entry,
            "final_ret_pct": final_ret,
            "peak_pct": peak_pct,
            "hit_10": hit_10,
            "hit_20": hit_20,
            "hit_30": hit_30,
            "category": category,
            
            # Predictor Features (All known before entry fill)
            "is_expiry_day": is_expiry_day,
            "delta_in": abs(float(raw.get("delta_in") or t.get("delta") or 0.65)),
            "iv_in": float(raw.get("iv_in") or 19.0),
            "entry_premium": entry,
            "room_pct": float(room_pct),
            "imp_rng": float(edge.get("imp_rng") or pb.get("rng") or 80.0),
            "imp_f": float(edge.get("imp_f") or pb.get("f") or 0.30),
            "fut_ofi60": float(edge.get("fut_ofi60") or 0.0),
            "fut_tot_imb": float(edge.get("fut_tot_imb") or 0.0),
            "fut_micro": float(edge.get("fut_micro") or 0.0),
            "rv15": float(edge.get("rv15") or 25.0),
            "iv_rv": float(edge.get("iv_rv") or 0.75),
            "pcr": float(edge.get("pcr") or 0.85),
            "sigma15": float(sig.get("sigma15") or 5.2),
            "regime_ext": float(w.get("regime_ext_pct") or 50.0),
            "vwap_str": float(w.get("vwap_stretch_share") or 0.50),
            "mv300": float(w.get("mv300") or 0.0),
            "abs_mv300": abs(float(w.get("mv300") or 0.0)),
            "bar1_body": float(w.get("bar1_body") or 2.0),
            "coherence_veto": int(adv.get("coherence", {}).get("veto", False) if isinstance(adv.get("coherence"), dict) else False),
            "book_veto": int(adv.get("book", {}).get("veto", False) if isinstance(adv.get("book"), dict) else False),
            "gex_veto": int(adv.get("gex_room", {}).get("veto", False) if isinstance(adv.get("gex_room"), dict) else False),
        }
        dataset.append(rec)

df = pd.DataFrame(dataset)
print(f"Total Master Trades Extracted: {len(df)}")
print("\n--- BASE RATE DISTRIBUTION OF OUTCOMES ---")
print(f"Hit >= 10% Target: {df['hit_10'].sum()} / {len(df)} ({df['hit_10'].mean()*100:.1f}%)")
print(f"Hit >= 20% Target: {df['hit_20'].sum()} / {len(df)} ({df['hit_20'].mean()*100:.1f}%)")
print(f"Hit >= 30% Target: {df['hit_30'].sum()} / {len(df)} ({df['hit_30'].mean()*100:.1f}%)")

print("\n--- CATEGORY BREAKDOWN ---")
cat_counts = df['category'].value_counts()
for cat in ["LOSER", "SMALL_WINNER", "MEDIUM_WINNER", "BIG_WINNER"]:
    cnt = cat_counts.get(cat, 0)
    print(f"  {cat:15s}: {cnt:3d} ({cnt/len(df)*100:.1f}%)")

# Save dataset for modeling
df.to_csv("research/council/trades_target_dataset.csv", index=False)
print("\nSaved dataset to research/council/trades_target_dataset.csv")
