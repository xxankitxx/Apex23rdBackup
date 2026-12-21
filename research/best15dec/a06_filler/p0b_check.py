import time, fkit as F
BK, K = F.BK, F.K
t0 = time.time(); by0, ref0, br0, has = F.bg_base(); print({k: len(v) for k, v in has.items()}, round(time.time() - t0, 1))
base_by, _ = BK.run(BK.CONDUCTORS["four"])
for md in ("a", "b", "c"):
    t1 = time.time(); by, ref, full = F.run("spot_pb45", mode=md); r = F.brief(by, ref, "spot_pb45", base_by)
    print(md, r["all36"], r["fill_all36"], r["refused"], r["days"], round(time.time() - t1, 1))
