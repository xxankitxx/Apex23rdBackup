"""r2_fade_exits: build a generator = (entry stream per day type) x (exit ladder per day type) from ladders.py.
Only the streams asked for are computed."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladders as LD
import r2fx


def one_stream(ctx, name):
    import xf
    D = ctx["D"]
    exp = bool(D["dte0"])
    if name == "hm":
        return LD._norm4(LD._gen("regime/gen_hmm_fadecalm.py")(ctx))
    if name in ("f20", "f60", "o15", "f3"):
        x3 = xf.streams(D)
        k = {"o15": "orb", "f3": "all"}.get(name, name)
        return [(i, s, t, {}) for (i, s, t, z) in x3[k]]
    if exp:
        return []
    if name == "ol":
        return LD._norm4(LD._gen("opening/gen_orb_late.py")(ctx))
    if name == "xf":
        return LD._norm4(LD._gen("squeeze/gen_xfade.py")(ctx))
    if name == "th":
        return LD._norm4(LD._gen("heavyweights/gen_thrust.py")(ctx))
    if name == "u4":
        return sorted(sum((one_stream(ctx, k) for k in ("ol", "xf", "hm", "th")), []), key=lambda s: s[0])
    raise KeyError(name)


def make(normal=None, expiry=None):
    """normal / expiry: list of (stream, ladder name) merged into one signal list (one position at a time, earliest
    signal first; on a tie the first listed part wins), or None to skip that day type."""
    def signals(ctx):
        r2fx.prep(ctx)
        parts = expiry if ctx["D"]["dte0"] else normal
        if not parts:
            return []
        V = LD.EV if ctx["D"]["dte0"] else LD.NV
        out = []
        for p, (sn, ln) in enumerate(parts):
            out += [(i, s, t, e, p) for (i, s, t, e) in LD.apply(ctx, one_stream(ctx, sn), V[ln])]
        out.sort(key=lambda x: (x[0], x[4]))
        return [x[:4] for x in out]
    return signals
