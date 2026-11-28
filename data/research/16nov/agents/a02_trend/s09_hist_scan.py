"""s09: every trend item as a yes/no veto on the OUT-OF-SAMPLE pullback trades (c20_9x real class, 135 normal
sessions before the recorded window, 393 trades). Day-clustered bootstrap; first half of the year against the second."""
from scanlib import candidates
from histlib import *

F = hist("c20_9x")
r = F.ret_pct.to_numpy(float)
print("out-of-sample pullback trades:", len(F), "sessions", F.day.nunique(), "winners %.0f%%" % (100 * (r > 0).mean()), "mean %.2f" % r.mean(),
      "sum %.0f" % r.sum(), "| half 1:", int((F.half == 1).sum()), "mean %.2f" % r[F.half == 1].mean(), "| half 2:", int((F.half == 2).sum()),
      "mean %.2f" % r[F.half == 2].mean())
items = [c[2:] for c in F.columns if c.startswith("w_")]
C = candidates(F, items=items, scopes=("NORM",), min_block=20)
print("candidates:", len(C))
rows = []
for c in C:
    x = line(F, c["mask"], c["text"])
    x["item"] = c["item"]
    rows.append(x)
T = pd.DataFrame(rows)
T.to_csv(os.path.join(HERE, "out_s09_hist_scan.csv"), index=False)
print("expected with p_diff<=0.05 by chance: %.1f, observed: %d" % (0.05 * len(T), int((T.p_diff <= 0.05).sum())))
print("expected with p_diff<=0.01 by chance: %.1f, observed: %d" % (0.01 * len(T), int((T.p_diff <= 0.01).sum())))
cols = ["label", "n", "share", "days", "L", "Wn", "win", "sum", "mean", "kept_mean", "p_diff", "p_neg", "h1_n", "h1_mean", "h1_kept", "h2_n", "h2_mean", "h2_kept"]
print("\nbest 40 by p_diff (blocked worse than kept):")
print(T.sort_values("p_diff").head(40)[cols].to_string(index=False))
ok = T[(T["mean"] < 0) & (T.h1_mean < T.h1_kept) & (T.h2_mean < T.h2_kept) & (T.h1_mean < 0) & (T.h2_mean < 0) & (T.p_diff <= 0.05)]
print("\nblocked lose in BOTH halves, worse than the kept in both, p_diff<=0.05:", len(ok))
print(ok.sort_values("sum")[cols].to_string(index=False))
# selection on half 1 only, then read half 2 (the honest count)
h1 = F[F.half == 1].reset_index(drop=True)
h2 = F[F.half == 2].reset_index(drop=True)
sel = []
for c in C:
    m = c["mask"]
    m1, m2 = m[(F.half == 1).to_numpy()], m[(F.half == 2).to_numpy()]
    if m1.sum() < 10 or m2.sum() < 10:
        continue
    a = line(h1, m1)
    if a.get("p_diff", 1) <= 0.05 and a["mean"] < 0:
        b = line(h2, m2)
        sel.append(dict(text=c["text"], h1_n=a["n"], h1_mean=a["mean"], h1_kept=a["kept_mean"], h1_p=a["p_diff"], h2_n=b["n"], h2_mean=b["mean"],
                        h2_kept=b["kept_mean"], h2_p=b["p_diff"], h2_sum=b["sum"]))
S = pd.DataFrame(sel)
print("\nselected on half 1 (p<=0.05, blocked mean<0):", len(S), "| of these, in half 2 blocked mean<0 and worse than kept:",
      int(((S.h2_mean < 0) & (S.h2_mean < S.h2_kept)).sum()) if len(S) else 0, "| half-2 p<=0.05:", int((S.h2_p <= 0.05).sum()) if len(S) else 0)
if len(S):
    print(S.sort_values("h2_p").to_string(index=False))
