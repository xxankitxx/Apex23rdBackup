import seqkit as kit
P = {}
def win(book, side, a, b):
    return lambda f: f["book"] == book and (side is None or f["side"] == side) and a <= f["hr"] < b
for a in (13.0, 13.25, 13.5, 13.75, 14.0, 14.25, 14.5):
    P["LPE_from%g" % a] = win("L", "PE", a, 24)
for a in (13.5, 14.0, 14.5): P["LCE_from%g" % a] = win("L", "CE", a, 24)
for a, b in ((11.5, 12.5), (11.75, 13), (12, 12.5), (12.5, 13), (12, 13.25), (12, 13.5), (11.5, 13)):
    P["B_%g_%g" % (a, b)] = win("B", None, a, b); P["BPE_%g_%g" % (a, b)] = win("B", "PE", a, b)
for a, b in ((10.5, 12), (10.75, 12), (11, 11.5), (11.5, 12), (11, 12.5), (11, 13), (11.25, 12)):
    P["P_%g_%g" % (a, b)] = win("P", None, a, b)
kit.sweep(2, P)
