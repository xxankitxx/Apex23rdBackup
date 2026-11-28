"""s12: is the 'no champion-size impulse' split of CH-break a knife-edge? Its neighbours: the impulse line at 30 / 40 /
50 points, the rent line at 1.0 / 1.25, the rent window 600 / 900 s. Twin run, pooled behind the live pool."""
import time
import numpy as np
import rules as R
import s05_run as S5


def noimp(c, line=40.0, W=900, thr=1.0):
    st = R.ch_brk(c, W, thr)
    small = np.abs(c.f["mom1200"]) < line
    return {s: m & small for s, m in st.items()}


V = {
    "no-impulse 40, rent900>=1 (as s08)": lambda c: noimp(c, 40.0),
    "no-impulse 30, rent900>=1": lambda c: noimp(c, 30.0),
    "no-impulse 50, rent900>=1": lambda c: noimp(c, 50.0),
    "no-impulse 40, rent900>=1.25": lambda c: noimp(c, 40.0, 900, 1.25),
    "no-impulse 40, rent600>=1": lambda c: noimp(c, 40.0, 600, 1.0),
}
t0 = time.time()
out, nsig = S5.run(V)
S5.report(out, nsig)
print(f"[{time.time() - t0:.0f} s]")
