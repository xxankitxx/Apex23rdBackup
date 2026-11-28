"""skeptic re-run of rx20 through arena.evaluate (read-only: minute-feature builder disabled, no record())."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena
_orig = arena._minute_feats
def _ro(day):
    if not os.path.exists(os.path.join(arena.FE, f"{day}.parquet")):
        return None                      # never build shared feature files
    return _orig(day)
arena._minute_feats = _ro
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\reentry"
t = time.time()
R = arena.evaluate(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20.py", name="rx20_verify",
                   splits=("found", "judged", "window"), day_types=("normal", "expiry"),
                   save=os.path.join(OUT, "trades_rx20_verify.parquet"))
R.to_csv(os.path.join(OUT, "repro_rows.csv"), index=False)
arena.report(R)
print("secs", round(time.time() - t))
