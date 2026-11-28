"""p6: arena.evaluate on F1's generator for the window split (certifies that the engine's numbers are arena's own;
not a new look: the same variant and the same sessions as p5)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand as H
import arena
R = arena.evaluate(os.path.join(H.HERE, "gen_F1_S4_hAp.py"), name="F1_S4_hAp", splits=("window",),
                   save=os.path.join(H.HERE, "certify_F1_window.parquet"))
arena.report(R)
arena.record(H.THEME, "F1_S4_hAp_arena_certify", R, note="arena.evaluate of finalist F1 on window = p5 engine numbers (certification, same look). "
             "pooled columns pool the cached champion with an account that already contains the champion: ignore them.")
