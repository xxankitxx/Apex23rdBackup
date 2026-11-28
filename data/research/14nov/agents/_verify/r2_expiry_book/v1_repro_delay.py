"""skeptic check of r2_expiry_book F2_book_pe: (1) reproduce with arena.evaluate on found / judged / window (expiry days;
the generator returns [] on normal days by its first line), (2) delay test: every stream's raw signal shifted +30 s and
+120 s, then the same added writer-flow exit applied causally from the NEW signal second (as xlib.book does)."""
import os, sys, time
OUT = os.path.dirname(os.path.abspath(__file__))
SRC = r"D:\ApexOptions\data\research\14nov\agents\r2_expiry_book"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, SRC)
import pandas as pd
import arena
import xlib as L
assert os.path.dirname(L.__file__) == SRC, L.__file__
GEN = os.path.join(SRC, "gen_book_pe.py")
SP = ("found", "judged", "window")


def make_delayed(d):
    parts = [(L.gk(0.80), dict(q=0.10)), (L.fb(), dict(q=0.10)), (L.hmm(10, 0.2, 0.7), dict(q=0.10, sides=("PE",)))]

    def signals(ctx):
        if not ctx["D"]["dte0"]:
            return []
        out = []
        for n, (fn, kw) in enumerate(parts):
            raw = fn(ctx) or []
            sh = [(int(s[0]) + d,) + tuple(s[1:]) for s in raw]
            for s in L.apply_exits(ctx, sh, **kw):
                out.append((n, s))
        out.sort(key=lambda x: (x[1][0], x[0]))
        return [s for _, s in out]
    return signals


rows = []
t0 = time.time()
for name, g in [("repro", GEN), ("delay30", make_delayed(30)), ("delay120", make_delayed(120))]:
    R = arena.evaluate(g, name=name, splits=SP, day_types=("expiry",), save=os.path.join(OUT, f"{name}_trades.parquet"))
    arena.report(R); sys.stdout.flush()
    print(f"[{name}] {time.time() - t0:.0f}s", flush=True)
    rows.append(R)
    pd.concat(rows, ignore_index=True).to_csv(os.path.join(OUT, "v1_results.csv"), index=False)
print("done", f"{time.time() - t0:.0f}s")
