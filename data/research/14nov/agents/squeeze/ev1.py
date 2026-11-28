import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
p = r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py"
R = arena.evaluate(p, name="xfade", splits=("found",), save=r"D:\ApexOptions\data\research\14nov\agents\squeeze\trades_xfade_found.parquet")
arena.report(R); arena.record("squeeze", "xfade_found_verify", R, "arena.evaluate of gen_xfade.py on found (table replay said 405.0, t 1.99)")
