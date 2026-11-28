"""probe: timing of context, each family's generator and pricing on two found sessions."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
SRC = {
    "champ": r"D:\ApexOptions\data\research\14nov\work\gen_champion.py",
    "calm": r"D:\ApexOptions\data\research\14nov\agents\regime\gen_hmm_fadecalm.py",
    "orb": r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py",
    "xfade": r"D:\ApexOptions\data\research\14nov\agents\squeeze\gen_xfade.py",
    "f3tp": r"D:\ApexOptions\data\research\14nov\agents\exits_fade\gen_fade3_tp20.py",
}
G = {k: arena.load_gen(v) for k, v in SRC.items()}
days = arena.sessions("found")
print(len(days), days[:3], days[-3:])
for d in [days[5], days[40]]:
    t = time.time(); ctx = arena.context(d); print(d, "ctx", round(time.time() - t, 2), "expiry", arena.is_expiry(d), "wx", arena.has_wx(d), "M", ctx["M"] is not None)
    for k, g in G.items():
        t = time.time(); s = g(ctx); print("  ", k, len(s), round(time.time() - t, 2), s[:3])
    t = time.time(); T = arena.run_day(ctx, G["champ"](ctx)); print("  price champ", len(T), round(time.time() - t, 2))
