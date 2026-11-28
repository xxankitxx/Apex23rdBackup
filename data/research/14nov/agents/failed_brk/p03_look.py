"""failed_brk 03: univariate look at the found events (standalone trades, before one-at-a-time)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, pandas as pd
E = pd.read_parquet(os.path.join(HERE, "events_found.parquet"))
E["typ"] = np.where(E.dte0, "exp", "norm")
E["half"] = np.where(E.day < "2026-07-28", "h1", "h2")
E["trend"] = np.where(E.m3600 > 0, "with60", "against60")
E["ttfb"] = pd.cut(E.ttf, [0, 60, 180, 420, 900, 1800])
E["Pb"] = pd.cut(E.P / E.em, [-1, 0.01, 0.03, 0.07, 0.2, 1])
E["mb"] = pd.cut(E.minute, [0, 45, 90, 150, 240, 300, 380])
E["ageb"] = pd.cut(E.age, [0, 300, 900, 1800, 10 ** 7])
pd.set_option("display.width", 250)
def tab(keys, cols=("ret_E0", "ret_E1", "ret_E2", "ret_E3")):
    g = E.groupby(keys, observed=True)
    A = g[list(cols)].mean().round(2)
    A["n"] = g.size(); A["days"] = g.day.nunique(); A["win0"] = g.ret_E0.apply(lambda x: (x > 0).mean()).round(2)
    print(A.to_string()); print()
print(len(E), "events", E.day.nunique(), "days")
tab(["typ", "fam", "c"])
tab(["typ", "fam", "half"])
tab(["typ", "trend"]); tab(["typ", "fam", "trend"])
tab(["typ", "ttfb"]); tab(["typ", "Pb"]); tab(["typ", "mb"]); tab(["typ", "ageb"])
