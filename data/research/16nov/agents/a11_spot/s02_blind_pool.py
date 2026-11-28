"""s02: each spot book added blindly to the live pool (behind, ahead), and alone. No conditions."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import json
SPOT = ["spot_dc12_t12", "spot_dc12_t12_first", "spot_dc12_t12_1130", "spot_dc12_t12_nolock", "spot_pb45", "spot_dual",
        "spot_dual_rg", "spot_dual_lvl", "spot_ft_prem10", "spot_orb45", "spot_dc12_t12_r002", "spot_pb45_r002",
        "spot_orb45_r002", "spot_dc12_t12_first_r003", "spot_orb45_r003", "spot_orb45_r005"]
base = lab.account()
sb = lab.summary(base, show=True)
out = {}
print(f"\n{'book':26s} {'mode':7s} {'sum':>8s} {'noBest':>8s} {'up':>3s} {'worst':>6s} {'tr':>4s} {'W':>3s} {'L':>3s} {'dSum':>7s} {'btr':>3s} {'wrs':>3s} {'p':>6s} {'nSpot':>5s} last5")
for b in SPOT:
    for mode, mem in (("alone", [b]), ("behind", lab.LIVE_POOL + [b]), ("ahead", [b] + lab.LIVE_POOL)):
        r = lab.account(members=mem)
        s = lab.summary(r)
        c = lab.compare(r, base, show=False, n_perm=5000)
        last5 = sum(list(s["by_day"].values())[-5:])
        print(f"{b:26s} {mode:7s} {s['sum_pct']:+8.1f} {s['sum_without_best_day']:+8.1f} {s['days_up']:3d} {s['worst_day']:+6.1f} {s['trades']:4d} {s['winners']:3d} {s['losers']:3d} "
              f"{c['sum_diff']:+7.1f} {c['better']:3d} {c['worse']:3d} {c['p_signflip']:6.3f} {s['owners'].get(b, 0):5d} {last5:+.0f}")
        out[f"{b}|{mode}"] = {"s": s, "c": c}
json.dump(out, open("s02_blind_pool.json", "w"), indent=1)
