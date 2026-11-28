"""reproduction check: arena.evaluate itself on one generator file (window split) vs the single pass (run_pass.py)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
arena._minute_feats = lambda day: None          # price-only idea; never build shared feature files
R = arena.evaluate(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_cusum_vote_s60.py"), name="cv_s60 (arena.evaluate)", splits=("window",))
arena.report(R)
arena.record("r2_skeptic_fixes", "cv_s60_repro_check", R, "reproduction of cv_s60 window via arena.evaluate (same variant, not a new one)")
