"""scalp p8: finalist 3 (expiry exhaustion bounce) through the unpatched harness, found + judged + window once;
and the random-entry CONTROL with the same exits on judged + window (baseline, not an idea)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
for g, sp in (("gen_scalp_expfade", ("found", "judged", "window")), ("gen_ctrl_expiry_random", ("found", "judged", "window"))):
    R = arena.evaluate(os.path.join(HERE, g + ".py"), name=g, splits=sp, day_types=("expiry",),
                       save=os.path.join(HERE, "trades_final", g + ".parquet"))
    arena.record("scalp", g + "|FINAL", R, "finalist 3 / its random-entry control, unpatched arena.evaluate, expiry days")
    R.to_csv(os.path.join(HERE, f"R_{g}.csv"), index=False)
    arena.report(R)
    print(flush=True)
print("done")
