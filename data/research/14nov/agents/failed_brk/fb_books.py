"""failed_brk finalists as unions of fb_gen.make parts (fixed on FOUND before any judged / window run)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fb_gen

# normal days: the prior-day high / low stop-hunt (poke through, back 6 pts inside within 30 min), reversion exit E3
PDX_N = dict(fams=("pdx",), c=6.0, ww=1800, days="normal", exn="E3")
# expiry days: the prior-day level stop-hunt (back 2 pts inside), champion's expiry ladder
PDX_X = dict(fams=("pdx",), c=2.0, ww=1800, days="expiry", exe="E0")
# expiry days: SLOW failure of the 15-minute opening range (held outside >= 7 min, then back 6 pts inside)
OR15_X = dict(fams=("or15",), c=6.0, ww=1800, ttf_min=420, days="expiry", exe="E0")
# normal days, more trades: failures of the opening ranges / day extreme decided 10:45-11:45, champion's ladder
MID_N = dict(fams=("or15", "or30", "day"), c=6.0, ww=1800, tmin=90, tmax=150, days="normal", exn="E0")


def union(*parts):
    gs = [fb_gen.make(p) for p in parts]

    def signals(ctx):
        out, seen = [], set()
        for g in gs:
            for s in g(ctx):
                if (s[0], s[1]) not in seen:
                    seen.add((s[0], s[1])); out.append(s)
        out.sort(key=lambda s: s[0])
        return out
    return signals
