import sys, os, re, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, brier_score_loss

from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

print("Loading diary data for 50-Agent Council Investigation...")
days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

eligible_books = ['c20_9x', 'c20_8x', 'c20_9y', 't28_fwd', 't28_fill', 'lvl_trail_rx', 'lvl_trail']

all_trades = []

for day in sorted(days_books):
    books = days_books[day]
    for bname in eligible_books:
        b = books.get(bname)
        if not b or not isinstance(b, dict):
            continue
        trades = b.get("trades", [])
        for tr in trades:
            entry = float(tr.get("entry") or 0.0)
            if entry <= 0:
                continue
                
            peak_pts = float(tr.get("peak_pts") or 0.0)
            if peak_pts > 0:
                peak_pct = (peak_pts / entry) * 100.0
            elif tr.get("gt_peak") is not None:
                peak_pct = float(tr.get("gt_peak"))
            elif tr.get("best_prem"):
                peak_pct = (float(tr["best_prem"]) / entry - 1.0) * 100.0
            else:
                peak_pct = max(0.0, float(tr.get("ret_pct") or 0.0))
                
            final_ret = float(tr.get("ret_pct") or 0.0)
            pnl_rs = float(tr.get("pnl_rs") or 0.0)
            hold_s = float(tr.get("t_out") or 0.0) - float(tr.get("t_in") or 0.0)
            
            w = tr.get("weather_trig") or {}
            edge = tr.get("edge_in") or {}
            sr = tr.get("sr_in") or {}
            sig = tr.get("signal") or {}
            pb = tr.get("pb") or {}
            adv = tr.get("advisors") or {}
            
            side = tr.get("rr") or ("CE" if "CE" in str(tr.get("key")) else "PE")
            room_pct = sr.get("room_up_pct") if side == "CE" else sr.get("room_dn_pct")
            if room_pct is None: room_pct = 5.0
            
            expiry = tr.get("expiry") or (str(tr.get("key")).split("|")[2] if "|" in str(tr.get("key")) else day)
            is_expiry = int(expiry == day)
            
            rec = {
                "day": day,
                "book": bname,
                "side": side,
                "key": tr.get("key"),
                "entry_px": entry,
                "peak_pct": peak_pct,
                "final_ret": final_ret,
                "pnl_rs": pnl_rs,
                "hold_s": hold_s,
                
                # Targets
                "hit_5": int(peak_pct >= 5.0),
                "hit_10": int(peak_pct >= 10.0),
                "hit_15": int(peak_pct >= 15.0),
                "hit_20": int(peak_pct >= 20.0),
                "hit_25": int(peak_pct >= 25.0),
                "hit_30": int(peak_pct >= 30.0),
                "hit_40": int(peak_pct >= 40.0),
                
                # Predictor Features strictly at entry
                "is_expiry": is_expiry,
                "entry_px": entry,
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
                "gex_veto": int(adv.get("gex_room", {}).get("veto", False) if isinstance(adv.get("gex_room"), dict) else False),
            }
            all_trades.append(rec)

df = pd.DataFrame(all_trades)
print(f"Total Candidate Trades Analyzed: {len(df)}")

print("\n--- TARGET PROGRESSION BASE RATES ---")
for t_pct in [5, 10, 15, 20, 25, 30, 40]:
    cnt = df[f"hit_{t_pct}"].sum()
    rate = df[f"hit_{t_pct}"].mean() * 100.0
    print(f"  Reached >= +{t_pct:2d}%: {cnt:4d} / {len(df)} ({rate:5.1f}%)")

print("\n--- CONDITIONAL SURVIVAL / RUNNER PROGRESSION ---")
print("Once a trade reaches milestone K, what is the probability it continues to Target T?")
for start_t in [5, 10, 15, 20]:
    subset = df[df[f"hit_{start_t}"] == 1]
    print(f"\nConditioned on reaching >= +{start_t}% (N={len(subset)}):")
    for next_t in [10, 15, 20, 25, 30, 40]:
        if next_t > start_t:
            cond_prob = subset[f"hit_{next_t}"].mean() * 100.0
            print(f"  P(Reach >= +{next_t}% | Reached >= +{start_t}%) = {cond_prob:5.1f}%")

# Train Advance Runner Probability Classifier
features = [
    "is_expiry", "entry_px", "room_pct", "imp_rng", "imp_f",
    "fut_ofi60", "fut_tot_imb", "fut_micro", "rv15", "iv_rv", "pcr",
    "sigma15", "regime_ext", "vwap_str", "mv300", "abs_mv300", "bar1_body",
    "coherence_veto", "gex_veto"
]

X = df[features].fillna(df[features].median())
y_runner = df["hit_20"].values

# Fit a Calibrated Random Forest & Gradient Boosting Model
rf = RandomForestClassifier(n_estimators=100, max_depth=5, min_samples_leaf=10, random_state=42)
rf.fit(X, y_runner)

gb = GradientBoostingClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42)
gb.fit(X, y_runner)

df["p_runner_rf"] = rf.predict_proba(X)[:, 1]
df["p_runner_gb"] = gb.predict_proba(X)[:, 1]
df["p_runner"] = (df["p_runner_rf"] + df["p_runner_gb"]) / 2.0

print("\n--- ADVANCE HOLDING CONVICTION: HIGH VS LOW RUNNER PROBABILITY ---")
df["conviction_decile"] = pd.qcut(df["p_runner"], q=5, labels=["Very Low", "Low", "Medium", "High", "Very High"])

agg = df.groupby("conviction_decile", observed=True).agg(
    n=("hit_20", "count"),
    p_runner_avg=("p_runner", "mean"),
    hit_10_rate=("hit_10", "mean"),
    hit_20_rate=("hit_20", "mean"),
    hit_30_rate=("hit_30", "mean"),
    avg_peak=("peak_pct", "mean"),
    avg_hold_s=("hold_s", "mean"),
    avg_final_ret=("final_ret", "mean")
)
print(agg.to_string())

# Save results for 50 agents synthesis
agg.to_json("research/council/conviction_deciles.json", indent=2)
df.to_csv("research/council/candidate_trades_with_conviction.csv", index=False)
print("\nSaved conviction data to research/council/candidate_trades_with_conviction.csv")
