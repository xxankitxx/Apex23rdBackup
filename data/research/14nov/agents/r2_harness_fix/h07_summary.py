"""r2_harness_fix h07: one table per finalist (alone / nulls / both pools / causal IV / fallback) and findings.json, the
machine-readable numbers behind each finding for the run owner. Reads h01..h06 outputs only.

    py -3.13 h07_summary.py
"""
import os, json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
R = pd.read_csv(os.path.join(HERE, "h04_rows.csv"))
NS = pd.read_csv(os.path.join(HERE, "h04_nulls.csv"))
J4 = json.load(open(os.path.join(HERE, "h04.json")))
J2 = json.load(open(os.path.join(HERE, "h02.json")))
M = json.load(open(os.path.join(HERE, "manifest.json")))
T5 = json.load(open(os.path.join(HERE, "h05_tests.json"))) if os.path.exists(os.path.join(HERE, "h05_tests.json")) else {}
J6 = json.load(open(os.path.join(HERE, "h06.json"))) if os.path.exists(os.path.join(HERE, "h06.json")) else {}
L3 = json.load(open(os.path.join(HERE, "leakrun2.json"))) if os.path.exists(os.path.join(HERE, "leakrun2.json")) else []
CM = pd.read_csv(os.path.join(HERE, "h04_pricing_cmp.csv"))

std = R[R["mode"] == "std"].copy()
key = ["idea", "split", "days"]
for m in ("zoh", "pczoh", "fixb", "bas"):
    x = R[R["mode"] == m][key + ["trades", "day_sum", "per_trade"]].rename(columns={"trades": f"trades_{m}", "day_sum": f"day_sum_{m}", "per_trade": f"per_trade_{m}"})
    std = std.merge(x, on=key, how="left")
for k in ("jit", "uni"):
    x = NS[NS.kind == k].rename(columns={"gen": "idea"})[key + ["null_day_sum", "null_pooled_gain", "null_prio_gain", "null_prio_gain_sd"]]
    x.columns = key + [f"{c}_{k}" for c in x.columns[3:]]
    std = std.merge(x, on=key, how="left")
std = std[std.trades > 0]
for k in ("jit", "uni"):
    std[f"prio_z_{k}"] = ((std.prio_gain - std[f"null_prio_gain_{k}"]) / std[f"null_prio_gain_sd_{k}"]).round(2)
cols = ["idea", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "null_day_sum_jit", "null_day_sum_uni",
        "pooled_gain", "null_pooled_gain_uni", "champ_displaced", "champ_displaced_ret_sum", "prio_gain", "null_prio_gain_jit", "null_prio_gain_uni",
        "prio_z_uni", "prio_preempted", "day_sum_zoh", "per_trade_zoh", "day_sum_pczoh", "trades_fixb", "day_sum_fixb", "day_sum_bas"]
S = std[cols]
S.to_csv(os.path.join(HERE, "h07_finalists.csv"), index=False)
with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_rows", 200):
    print(S.to_string(index=False))

# the pool effect over all finalists and splits
agg = std.groupby("split")[["pooled_gain", "prio_gain", "null_pooled_gain_uni", "null_prio_gain_uni", "null_pooled_gain_jit", "null_prio_gain_jit",
                            "champ_displaced", "champ_displaced_ret_sum"]].sum().round(1)
print(agg.to_string())
iv = std.groupby("days")[["day_sum", "day_sum_zoh", "day_sum_pczoh", "trades"]].sum().round(1)
iv["zoh_cost_per_trade"] = ((iv.day_sum - iv.day_sum_zoh) / iv.trades).round(2)
print(iv.to_string())

leak = pd.DataFrame(L3)
F = dict(
    data_state=dict(frozen_at=M["frozen_at"], sig_file=M["champion_sig_file"], sig_now=M["champion_sig_now"], by_split=M["by_split"],
                    champion_cache=J4["champion_cache_check"], v2_equals_arena_run_day=not J2["v2_mismatch"]),
    a_pool=dict(by_split=agg.reset_index().to_dict("records")),
    b_drops=dict(total=J2["n_drops"], table=J4.get("drops")),
    c_meta=J4["meta_c"], d_basis=J4["basis_d"], d_parity=J4["parity_forward"],
    e_iv=dict(per_trade=CM[CM.gen == "ALL"].to_dict("records"), by_daytype=iv.reset_index().to_dict("records")),
    multiple_testing=J4["multiple_testing"],
    tests=T5, patch_check=J6,
    leakcheck2=leak.drop(columns=[c for c in ("leaks", "sensitivity") if c in leak]).to_dict("records") if len(leak) else [],
    finalists=json.loads(S.to_json(orient="records")))
json.dump(F, open(os.path.join(HERE, "findings.json"), "w"), indent=1, default=str)
if len(leak):
    print(leak.groupby(["src", "status"]).size().to_string())
