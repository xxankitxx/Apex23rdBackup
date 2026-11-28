"""second pass: the three fades in one book (exits_fade: default ladder, rt60, tp20), unchanged, through the same port.
Found: arm A (the arena) and C (the 1-minute port); pre-holdout: C."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import port, arena
EF = os.path.join(port.AG, "exits_fade")
G = {k: port._load(os.path.join(EF, f"gen_{k}.py")) for k in ("fade3_ref", "fade3_rt60", "fade3_tp20")}
rows = []; t0 = time.time()
for n, d in enumerate(port.found_days()):
    real = arena.context(d); syn = port.ctx_1m(d)
    for k, g in G.items():
        if real is not None:
            rows += [dict(t, variant=k, arm="A", split="found") for t in arena.run_day(real, g(real) or [])]
        if syn is not None:
            rows += [dict(t, variant=k, arm="C", split="found") for t in arena.run_day(syn, port.snap(g(syn)), mode="model")]
print("found", round(time.time() - t0), "s", flush=True)
for n, d in enumerate(port.pre_days()):
    syn = port.ctx_1m(d)
    if syn is None:
        continue
    for k, g in G.items():
        rows += [dict(t, variant=k, arm="C", split="pre") for t in arena.run_day(syn, port.snap(g(syn)), mode="model")]
T = pd.DataFrame(rows)
T[T.split == "found"].to_parquet(os.path.join(port.HERE, "trades_found_fade3.parquet"))
T[T.split == "pre"].to_parquet(os.path.join(port.HERE, "trades_pre_fade3.parquet"))
print("done", round(time.time() - t0), "s", flush=True)
