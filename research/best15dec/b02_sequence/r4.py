import os, itertools, seqkit as kit, rules as RU
K = list(RU.R); S = {k: k[0] for k in K}; P = {}
for n in (2, 3):
    for c in itertools.combinations(K, n): P["combo_" + "".join(S[k] for k in c)] = RU.anyof(*c)
for c in (("A","B","C","D"), ("A","B","C","E"), ("A","B","C","D","E"), ("A","B","C","D","E","F"), ("A","B","D","E","F","G","H"), ("A","B","C","D","E","F","G","H"), ("A","B","D","E"), ("A","B","D","E","F"), ("A","B","C","F"), ("A","B","D","G"), ("A","B","C","D","F")):
    P["combo_" + "".join(c)] = RU.anyof(*[k for k in K if k[0] in c])
names = list(P)[int(os.environ.get("LO", 0)):int(os.environ.get("HI", 999))]
print(len(P), "combos; running", len(names))
kit.sweep(4, {n: P[n] for n in names})
