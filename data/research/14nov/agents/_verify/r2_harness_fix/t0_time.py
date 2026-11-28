import sys, time, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
for sp in ("found","judged","window"):
    ds = arena.sessions(sp)
    ne = sum(arena.is_expiry(d) for d in ds)
    nwx = sum(arena.has_wx(d) for d in ds)
    nfe = sum(os.path.exists(os.path.join(arena.FE, d + ".parquet")) for d in ds if arena.has_wx(d))
    print(sp, len(ds), "expiry", ne, "has_wx", nwx, "feat files for wx days", nfe)
gen = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py")
for d in arena.sessions("found")[:3]:
    t = time.time(); ctx = arena.context(d); t1 = time.time()
    s = gen(ctx); tr = arena.run_day(ctx, s); t2 = time.time()
    print(d, round(t1-t, 2), round(t2-t1, 2), s, [(x["i_in"], x["side"], round(x["ret"],2), x["price"]) for x in tr])
