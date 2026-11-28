import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import sweep, arena
H = r"D:\ApexOptions\data\research\14nov\agents\sisters"
V = {n: (arena.load_gen(rf"{H}\{n}.py"), ("normal", "expiry")) for n in ("gen_broad_follow", "gen_corr_follow", "gen_price_follow")}
out = sweep.evaluate_many(V, split="found", note="arena found (run_day on the generator)", save_trades=rf"{H}\found_trades.parquet")
R = sweep.show(out)
R.to_csv(rf"{H}\found_arena.csv", index=False)
