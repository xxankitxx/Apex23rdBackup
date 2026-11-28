"""arena.evaluate itself on the generator (the harness call), to confirm verify.py's per-session loop matches it."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
arena._minute_feats = lambda day: None          # generator never reads ctx["M"]; never build shared feature files
splits = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("window",)
R = arena.evaluate(r"D:\ApexOptions\data\research\14nov\agents\exits_fade\gen_fade3_rt60.py", name="fade3_rt60", splits=splits)
arena.report(R)
R.to_csv(os.path.join(HERE, "eval_" + "_".join(splits) + ".csv"), index=False)
