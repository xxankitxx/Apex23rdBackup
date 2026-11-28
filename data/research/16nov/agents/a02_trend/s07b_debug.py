from common import *
F = pd.read_pickle(os.path.join(HERE, "out_s07_feats_check.pkl"))
for it in ("pos_in_range", "vwap_ext", "er_day", "give"):
    print(it, "mine non-null", F[it].notna().sum(), "photo non-null", pd.to_numeric(F["w_" + it], errors="coerce").notna().sum())
    print(F.groupby("book").apply(lambda g: pd.Series({"mine": g[it].notna().sum(), "photo": pd.to_numeric(g["w_" + it], errors="coerce").notna().sum()})))
print(F[["day", "book", "i", "pos_in_range", "w_pos_in_range", "vwap_ext", "w_vwap_ext", "give", "w_give"]].head(40).to_string())
