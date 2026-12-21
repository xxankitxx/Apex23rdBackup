from ck import *
def theta_rule(thr, who):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        f = ctx["feat"]
        if f and np.isfinite(f["theta_pct_min"]) and f["theta_pct_min"] > thr: return "C: slow decay, theta over %.3f" % thr
    return rule
def dte_rule(n, who):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        if DTE[day] >= n: return "C: %d+ days from expiry" % n
    return rule
def bands_rule(bs, who):
    def rule(day, trig, m, t, closed, ctx):
        if who and m["book"] not in who: return None
        if band(day) in bs: return "C: band %s" % band(day)
    return rule
