import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import scan, calc, arena, numpy as np, lab1s
days = arena.sessions("found")[::12]
acc = {}
cnt = {}
for d in days:
    ctx = arena.context(d)
    if ctx is None: continue
    F = calc.features(ctx)
    for k in ("v120","v300","a300","v600","a600","ke300","ke600","ke1200","x1800","d1200"):
        acc.setdefault(k, []).append(F[k][900:20700])
    for name, fn in {"brake6": lambda: calc.fade_brake(F, z=0.6), "brake4": lambda: calc.fade_brake(F, z=0.4),
                     "turn6": lambda: calc.fade_turn(F, z=0.6), "infl6": lambda: calc.fade_inflect(F, z=0.6),
                     "ign": lambda: calc.ignite(F), "agree": lambda: calc.agree(F), "ke2": lambda: calc.energy(F, k0=2.0),
                     "spr5": lambda: calc.spring(F, x0=0.5), "spr35": lambda: calc.spring(F, x0=0.35),
                     "fade20": lambda: lab1s.sig_fade(ctx["D"], 20, 0.6)}.items():
        cnt.setdefault(name, []).append(len(fn()))
for k, v in acc.items():
    a = np.concatenate(v); a = a[np.isfinite(a)]
    print(k, np.round(np.percentile(a, [1, 5, 25, 50, 75, 95, 99]), 3))
for k, v in cnt.items(): print(k, v, np.mean(v))
