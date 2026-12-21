import who as W
S = W.SHORT
def cells(txt):
    inv = {v: k for k, v in S.items()}
    return {(inv[c[0]], inv[c[2]]) for c in txt.split()}
def rule_of(txt, minutes=60, loss=True, same_side=True):
    on = cells(txt)
    return W.make(lambda lf, cf, lb, cb: (lf, cf) in on, minutes=minutes, loss=loss, same_side=same_side)
