"""E3: where does the pooled gain come from? Pooled account = champion first on a tie, no pause. Split the idea's and
the champion's trades into taken / blocked, per split (found from the found run, judged + window from the final run)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, rlab
C = arena.champion_trades()
for g in sys.argv[1:]:
    T = pd.concat([pd.read_parquet(f"trades_found_{g}.parquet"), pd.read_parquet(f"trades_final_{g}.parquet")], ignore_index=True)
    for sp in ("found", "judged", "window"):
        dd = rlab.days_of(sp)
        for typ in ("normal", "expiry"):
            ds = [d for d, t in dd.items() if t == typ]
            Ti = T[T.day.isin(ds)].assign(src="idea"); Tc = C[C.day.isin(ds)].assign(src="champ")
            if not len(Ti):
                continue
            P = arena.pool(Tc, Ti)
            key = lambda df: set(zip(df.day, df.i_in, df.src))
            kp = key(P)
            def part(df):
                m = np.array([k in kp for k in zip(df.day, df.i_in, df.src)]) if len(df) else np.array([], bool)
                return df[m], df[~m]
            ik, ib = part(Ti); ck, cb = part(Tc)
            f = lambda x: f"{len(x):4d} x {x.ret.mean() if len(x) else 0:+6.2f} = {x.ret.sum() if len(x) else 0:+7.1f}"
            # champion trades blocked: in calm state? (state of the idea's HMM at the champion's entry)
            print(f"{g:18s} {sp:6s} {typ:6s} idea taken {f(ik)} | idea blocked {f(ib)} | champ kept {f(ck)} | champ BLOCKED {f(cb)}")
