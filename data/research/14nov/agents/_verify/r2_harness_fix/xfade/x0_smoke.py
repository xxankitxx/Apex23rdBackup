import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x1_all as X, arena
for d in arena.sessions("found")[:3]:
    t = time.time(); ctx = arena.context(d); t1 = time.time()
    s = X.wrapped(ctx); t2 = time.time()
    tr = arena.run_day(ctx, s)
    print(d, round(t1-t, 2), round(t2-t1, 2), len(s), [(x["i_in"], x["side"], round(x["ret"],2), x["price"]) for x in tr])
print({k: len(v) for k, v in X.ST.items()})
for sp in ("found","judged","window"):
    ds = arena.sessions(sp); nn = [d for d in ds if not arena.is_expiry(d)]
    print(sp, len(ds), "normal", len(nn), "normal with wx", sum(arena.has_wx(d) for d in nn), "REC", sum(d in arena.REC for d in nn))
