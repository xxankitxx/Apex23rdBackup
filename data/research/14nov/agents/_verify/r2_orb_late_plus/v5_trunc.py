"""Causal truncation test for gen_orbl_rev45: for every session in found / judged / window and every signal at second
i, re-run the generator on a copy of the session whose fwd / fs after i are NaN; the signal (second, side, tag and
exits dict) must be reproduced exactly. Uses lab1s.session only (the generator reads ctx["D"] only).
py -3.13 v5_trunc.py"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import arena, lab1s
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
G = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus\gen_orbl_rev45.py")
n_sig = n_ok = n_days = 0; bad = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if d not in lab1s.meta():
            continue
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        D = lab1s.session(d, fwd=FL.load_day(d)["fwd"].copy()) if d in arena.REC else lab1s.session(d)
        if D is None:
            continue
        n_days += 1
        sig = G(dict(D=D, day=d)) or []
        for s in sig:
            i = int(s[0]); n_sig += 1
            D2 = FL.Day(dict(D))
            f2 = np.array(D["fwd"], float).copy(); f2[i + 1:] = np.nan
            s2 = np.array(D["fs"], float).copy(); s2[i + 1:] = np.nan
            D2["fwd"] = f2; D2["fs"] = s2
            sig2 = [x for x in (G(dict(D=D2, day=d)) or []) if int(x[0]) <= i]
            m = [x for x in sig2 if int(x[0]) == i and x[2] == s[2]]
            same = bool(m) and m[0][1] == s[1] and m[0][2] == s[2] and json.dumps(m[0][3:] , default=str) == json.dumps(s[3:], default=str)
            prior_same = [tuple(x[:3]) for x in sig if int(x[0]) <= i] == [tuple(x[:3]) for x in sig2]
            if same and prior_same:
                n_ok += 1
            else:
                bad.append(dict(day=d, i=i, orig=str(s), trunc=str(sig2)))
res = dict(days=n_days, signals=n_sig, identical=n_ok, mismatches=bad[:20], n_bad=len(bad))
json.dump(res, open(os.path.join(HERE, "v5_trunc.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
