"""the finalists, ONCE each on a held-out split (judged or window), after tuning on found was finished."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import sweep, arena
H = r"D:\ApexOptions\data\research\14nov\agents\sisters"
sp = sys.argv[1]
assert sp in ("judged", "window")
V = {n: (arena.load_gen(rf"{H}\{n}.py"), ("normal", "expiry")) for n in ("gen_broad_follow", "gen_corr_follow", "gen_price_follow")}
out = sweep.evaluate_many(V, split=sp, note=f"FINAL {sp} (once){' -- rerun with the minute inputs rebuilt from raw bars (first run had inputs on 1 of 18 sessions)' if sp == 'window' else ''}", save_trades=rf"{H}\{sp}_trades.parquet")
R = sweep.show(out)
R.to_csv(rf"{H}\{sp}_arena.csv", index=False)
import pandas as pd
T = pd.read_parquet(rf"{H}\{sp}_trades.parquet") if len(R) else None
import gen_lib; have = [d for d in arena.sessions(sp) if arena.context(d) is not None and gen_lib.prep(arena.context(d)) is not None]
print("sessions with captured minute data in", sp, ":", len(have), "of", len(arena.sessions(sp)))
