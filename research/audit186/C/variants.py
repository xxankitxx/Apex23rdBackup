import sys
sys.path.insert(0, "D:/ApexOptions")
from apex import config
keys = ["spot_trail","prem_tgt","prem_stop","lock_pct","lock_trail_pct","pb_flatten","max_hold_s","dte0_max_hold_s","council","fill_tgt","fill_stop","lvl_book","prem_hard_stop","gt_min","d_star","fade_switch","gen","exit_book","hard_stop","gain_trail","twin"]
for b in ["ts_c20_9y","spot_orb45","apex_edge","noise_brk","spot_pb45"]:
    v = config.VARIANTS[b]
    print(b, {k: v.get(k) for k in keys if k in v})
    print("   extra exitish:", {k: v[k] for k in v if any(s in k for s in ("stop","tgt","trail","hold","flat","lock","gt_","exit")) and k not in keys})
print(config.ZERO_DTE_FLATTEN, config.EXPIRY_FLATTEN, config.FLATTEN_AT, config.EXIT_DEFER_MAX_S)
