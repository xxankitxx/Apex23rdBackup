"""
100-Agent Council: Unified Market Episode Clustering & Deep Feature Autopsy
Extracts distinct >=25-30pt ATM expansion episodes across 18 non-expiry days
and analyzes pre-move micro-patterns, order flow, heavyweights, and weather.
"""
import os, sys, glob, datetime, json
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

df_raw = pd.read_csv("research/council/all_atm_expansion_candidates.csv")
print(f"Total raw candidate rows: {len(df_raw)}")

# Cluster overlapping moves on the same day and side
# An episode is defined by:
# Same day, same side (CE or PE)
# Start times within 15 minutes of each other OR overlapping peak windows
clustered_episodes = []

for (day, side), group in df_raw.groupby(["day", "side"]):
    # Sort by t_start_s
    group = group.sort_values("t_start_s").reset_index(drop=True)
    
    current_cluster = [group.iloc[0]]
    
    for idx in range(1, len(group)):
        row = group.iloc[idx]
        prev = current_cluster[-1]
        
        # If start time is within 15 minutes of previous cluster start, or start is before previous peak
        if row["t_start_s"] <= prev["t_peak_s"] + 300 or row["t_start_s"] - current_cluster[0]["t_start_s"] <= 900:
            current_cluster.append(row)
        else:
            # Finalize current cluster
            c_df = pd.DataFrame(current_cluster)
            # Pick the strike that was closest to ATM at start
            c_df["abs_atm"] = c_df["dist_from_atm"].abs()
            best_strike_row = c_df.sort_values("abs_atm").iloc[0]
            # Max pts gain across the cluster
            max_gain_row = c_df.sort_values("pts_gain", ascending=False).iloc[0]
            
            clustered_episodes.append({
                "day": day,
                "side": side,
                "strike_atm": int(best_strike_row["strike"]),
                "strike_max_gain": int(max_gain_row["strike"]),
                "t_start_s": int(c_df["t_start_s"].min()),
                "t_peak_s": int(c_df["t_peak_s"].max()),
                "time_start": FL.hm(int(c_df["t_start_s"].min())),
                "time_peak": FL.hm(int(c_df["t_peak_s"].max())),
                "duration_min": round((int(c_df["t_peak_s"].max()) - int(c_df["t_start_s"].min())) / 60.0, 1),
                "atm_p_start": float(best_strike_row["p_start"]),
                "atm_p_peak": float(best_strike_row["p_peak"]),
                "atm_pts_gain": float(best_strike_row["pts_gain"]),
                "atm_ret_pct": float(best_strike_row["ret_pct"]),
                "max_pts_gain": float(max_gain_row["pts_gain"]),
                "max_ret_pct": float(max_gain_row["ret_pct"]),
                "fwd_start": float(c_df["fwd_start"].dropna().iloc[0]) if len(c_df["fwd_start"].dropna()) else None,
                "fwd_peak": float(c_df["fwd_peak"].dropna().iloc[-1]) if len(c_df["fwd_peak"].dropna()) else None,
                "fwd_move": float(c_df["fwd_move"].dropna().max()) if len(c_df["fwd_move"].dropna()) else None,
                "num_strikes_participating": len(c_df["strike"].unique()),
            })
            current_cluster = [row]
            
    if current_cluster:
        c_df = pd.DataFrame(current_cluster)
        c_df["abs_atm"] = c_df["dist_from_atm"].abs()
        best_strike_row = c_df.sort_values("abs_atm").iloc[0]
        max_gain_row = c_df.sort_values("pts_gain", ascending=False).iloc[0]
        clustered_episodes.append({
            "day": day,
            "side": side,
            "strike_atm": int(best_strike_row["strike"]),
            "strike_max_gain": int(max_gain_row["strike"]),
            "t_start_s": int(c_df["t_start_s"].min()),
            "t_peak_s": int(c_df["t_peak_s"].max()),
            "time_start": FL.hm(int(c_df["t_start_s"].min())),
            "time_peak": FL.hm(int(c_df["t_peak_s"].max())),
            "duration_min": round((int(c_df["t_peak_s"].max()) - int(c_df["t_start_s"].min())) / 60.0, 1),
            "atm_p_start": float(best_strike_row["p_start"]),
            "atm_p_peak": float(best_strike_row["p_peak"]),
            "atm_pts_gain": float(best_strike_row["pts_gain"]),
            "atm_ret_pct": float(best_strike_row["ret_pct"]),
            "max_pts_gain": float(max_gain_row["pts_gain"]),
            "max_ret_pct": float(max_gain_row["ret_pct"]),
            "fwd_start": float(c_df["fwd_start"].dropna().iloc[0]) if len(c_df["fwd_start"].dropna()) else None,
            "fwd_peak": float(c_df["fwd_peak"].dropna().iloc[-1]) if len(c_df["fwd_peak"].dropna()) else None,
            "fwd_move": float(c_df["fwd_move"].dropna().max()) if len(c_df["fwd_move"].dropna()) else None,
            "num_strikes_participating": len(c_df["strike"].unique()),
        })

df_unified = pd.DataFrame(clustered_episodes)
# Filter for ATM moves >= 25.0 points
df_unified = df_unified[df_unified["atm_pts_gain"] >= 25.0].reset_index(drop=True)
print(f"Total Unified >=25pt ATM Move Episodes across 18 non-expiry days: {len(df_unified)}")
print(f"CE (Bullish Rallies): {len(df_unified[df_unified['side']=='CE'])}")
print(f"PE (Bearish Drops): {len(df_unified[df_unified['side']=='PE'])}")
print(f"Average ATM Premium Gain: {df_unified['atm_pts_gain'].mean():.2f} pts")
print(f"Max ATM Premium Gain: {df_unified['atm_pts_gain'].max():.2f} pts")
print(f"Average Duration: {df_unified['duration_min'].mean():.1f} min")

df_unified.to_csv("research/council/unified_atm_expansion_episodes.csv", index=False)
print("\nTop 15 Episodes:")
print(df_unified[["day", "side", "time_start", "time_peak", "duration_min", "strike_atm", "atm_p_start", "atm_p_peak", "atm_pts_gain", "atm_ret_pct", "fwd_move"]].head(15))
