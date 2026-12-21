import time, fkit as F
BK, K = F.BK, F.K
t0 = time.time()
base_by, _ = BK.run(BK.CONDUCTORS["four"]); print(K.line("four", K.evaluate(base_by)))
by, ref = BK.run(BK.CONDUCTORS["four"], BK.bg()); print(K.line("B+G kit", K.evaluate(by)), len(ref))
by, ref, _ = F.run(None); print(K.line("B+G mine", K.evaluate(by)), len(ref), round(time.time() - t0, 1))
print(len(F.OUTSIDE), "outside books", len(K.DAYS), K.H1[:2], K.H2[:2], K.LIVE[:2])
print(sorted({F.fam(b) for b in F.OUTSIDE}))
for md in ("a", "b", "c", "always"):
    t1 = time.time(); by, ref, full = F.run("spot_pb45", mode=md); r = F.brief(by, ref, "spot_pb45", base_by)
    print(md, r["all36"], r["fill_all36"], r["refused"], r["days"], round(time.time() - t1, 1))
print(by[K.DAYS[0]][0])
