"""arena scoring of the frozen finalists: found (in-sample, the model was fitted there), then judged + window ONCE."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arena

TH = "ml_linear"
for name, note in (("A", "frozen mirrored ridge per block, 4 blocks, q0.03; LOMO-CV OOF in found -0.31/trade, -96 day_sum"),
                   ("B", "frozen mirrored ridge 10:00-11:30 only (gap + tod), q0.05; LOMO-CV OOF +1.53/trade t0.71")):
    for sp in (("found",), ("judged", "window")):
        t0 = time.time()
        R = arena.evaluate(os.path.join(HERE, f"gen_{name}.py"), name=f"ml_{name}", splits=sp,
                           save=os.path.join(HERE, f"trades_{name}_{'_'.join(sp)}.parquet"))
        arena.record(TH, f"ml_{name}_{'_'.join(sp)}", R, note)
        arena.report(R)
        print("elapsed", round(time.time() - t0), flush=True)
print("ALLDONE")
