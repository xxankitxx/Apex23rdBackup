"""reentry core: 'follow the reversal that threw us out'.

Anchors are trades of shadow books priced through the harness itself (arena.run_day): the champion's own entries
(gen_champion) and the fade union (lab1s.sig_fade 20 min / 0.6 sigma and 60 min / 0.7 sigma), and, with chain=True,
this book's own trades. After an anchor trade exits (not by its stop-loss when skip_sl), watch the smoothed forward
for W seconds: the first second it stands K day-sigmas (meta em) beyond the exit level AGAINST the anchor's
direction, buy the OTHER side. Every read is of rows <= the decision second: the anchor's exit is known at its exit
second, the trigger scans forward from there one second at a time. Normal days only unless expiry=True."""
import sys, heapq
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lab1s, gen_champion, fam

OPP = {"CE": "PE", "PE": "CE"}


def fade_sigs(D):
    return sorted(lab1s.sig_fade(D, 20, 0.6) + lab1s.sig_fade(D, 60, 0.7))


def _trigger(fs, io, side, K, em, W, t1):
    sg = 1.0 if side == "CE" else -1.0
    j1 = min(io + W, t1)
    if j1 <= io:
        return None
    p = sg * fs[io:j1 + 1]
    ref = p[0]
    if ref != ref:
        return None
    w = np.flatnonzero(p <= ref - K * em)
    return io + int(w[0]) if len(w) else None


def make(K=0.25, W=1800, bases=("champ", "fade"), chain=True, skip_sl=True, expiry=False, exits=None, tag="rx"):
    def signals(ctx):
        D = ctx["D"]
        if D["dte0"] and not expiry:
            return []
        em = ctx["meta"].get("em")
        if not em or em != em:
            return []
        fs = D["fs"]
        P = arena.EXP if D["dte0"] else arena.NORM
        anchors = []
        if "champ" in bases:
            anchors += arena.run_day(ctx, gen_champion.signals(ctx))
        if "fade" in bases:
            anchors += arena.run_day(ctx, fade_sigs(D))
        if "brk" in bases:                     # shadow breakout book (fam.sig_brk, the 20-minute 40-point breakout)
            anchors += arena.run_day(ctx, fam.sig_brk(D, ctx["X"], W=1200, vmin=40.0, gap=900))
        if "dayx" in bases:                    # shadow new-day-extreme book (fam.sig_dayx)
            anchors += arena.run_day(ctx, fam.sig_dayx(D, ctx["X"]))
        if "pseudo" in bases:                  # PLACEBO: no trade at all, an anchor every 600 s in the 20-min trend's direction
            m = ctx["X"]["mom1200"]
            anchors += [dict(i_out=i, side=("CE" if m[i] > 0 else "PE"), why="PSEUDO") for i in range(1200, P["t1"], 600) if m[i] == m[i] and m[i] != 0]
        heap = []
        for b in anchors:
            if skip_sl and b["why"] == "SL":
                continue
            j = _trigger(fs, b["i_out"], b["side"], K, em, W, P["t1"])
            if j is not None:
                heapq.heappush(heap, (j, OPP[b["side"]]))
        out = []; free = P["t0"]
        while heap:
            j, side = heapq.heappop(heap)
            if j < free:
                continue
            sig = (j, side, tag, exits) if exits else (j, side, tag)
            T = arena.run_day(ctx, [sig])
            if not T:
                continue
            t = T[0]
            out.append(sig)
            free = t["i_out"] + int((exits or {}).get("cool", P["cool"]))
            if chain and not (skip_sl and t["why"] == "SL"):
                k = _trigger(fs, t["i_out"], side, K, em, W, P["t1"])
                if k is not None:
                    heapq.heappush(heap, (k, OPP[side]))
        return out
    return signals
