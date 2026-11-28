"""Diagnostics AFTER the finalists were frozen and scored (nothing here chooses a candidate):
(1) crowding: each F1 stream ALONE in its F1 window vs its trades inside the F1 union, every split;
(2) one official arena.evaluate of F1 on the window split, to confirm the sealed-bank replay numbers."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandas as pd, numpy as np
import council as C, arena

CH = arena.champion_trades()
BK = {"found": pd.read_parquet(os.path.join(HERE, "bank_found.parquet")),
      "judged": pd.read_parquet(os.path.join(HERE, "bank_sealed_judged.parquet")),
      "window": pd.read_parquet(os.path.join(HERE, "bank_sealed_window.parquet"))}
SPEC = {"normal": [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00"), ("thr", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("xf", "09:45", "13:00")],
        "expiry": [("f3rt", "09:45", "13:00"), ("s10", "09:45", "13:00")]}
rows = []
for sp, B in BK.items():
    DD = C.day_types_of(sp)
    for typ, units in SPEC.items():
        d = DD[typ]
        U = C.replay(B, units, typ); U = U[U.day.isin(d)]
        for u in units:
            A = C.replay(B, [u], typ); A = A[A.day.isin(d)] if len(A) else A
            ra = arena.stats(A, d); ui = U[U.stream == u[0]]
            rows.append(dict(split=sp, days=typ, stream=u[0], alone_tr=ra.get("trades", 0), alone_pt=ra.get("per_trade"), alone_ds=ra.get("day_sum", 0),
                             alone_t=ra.get("t"), in_union_tr=len(ui), in_union_pt=round(ui.ret.mean(), 2) if len(ui) else None))
        ru = arena.stats(U, d)
        rows.append(dict(split=sp, days=typ, stream="UNION", alone_tr=ru.get("trades"), alone_pt=ru.get("per_trade"), alone_ds=ru.get("day_sum"), alone_t=ru.get("t")))
D = pd.DataFrame(rows)
print(D.to_string(index=False), flush=True)
D.to_csv(os.path.join(HERE, "f2_crowding.csv"), index=False)

R = arena.evaluate(os.path.join(HERE, "gen_council_am.py"), name="F1_council_am", splits=("window",),
                   save=os.path.join(HERE, "f2_eval_window_trades.parquet"))
arena.report(R)
R.to_csv(os.path.join(HERE, "f2_eval_window.csv"), index=False)
arena.record("r2_tod_fade_council", "F1_council_am_arena_window_check", R, "official arena.evaluate on window, confirms the sealed bank replay")
