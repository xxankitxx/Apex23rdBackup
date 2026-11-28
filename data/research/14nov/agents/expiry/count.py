import sys; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena, lab1s, os
for sp in ("found","judged","window"):
    days = arena.sessions(sp)
    ex = [d for d in days if arena.is_expiry(d)]
    exw = [d for d in ex if arena.has_wx(d)]
    exf = [d for d in exw if (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    nw = [d for d in days if not arena.is_expiry(d) and arena.has_wx(d)]
    print(sp, len(days), "expiry", len(ex), "with wx", len(exw), "with fut", len(exf), "normal with wx", len(nw))
    print("  ", exf)
    print("   expiry no wx:", [d for d in ex if not arena.has_wx(d)])
C = arena.champion_trades()
print(C.columns.tolist()); print(len(C))
E = C[C.day.isin([d for d in arena.sessions() if arena.is_expiry(d)])]
print("champ expiry trades", len(E), E.ret.mean(), (E.ret>0).mean())
print(E.groupby("day").ret.agg(["count","mean"]).to_string())
