# small extract of the two big tables (only purchases with recorded levels, only the columns needed)
from lib23 import *
cols = "session book row rr expiry key t_in qty support support_label resistance resistance_label levels_px".split()
extra = {(r["session"], r["book"], r["row"]): (r["sup_unique"], r["res_unique"]) for r in read(DOCS / "195A_RECORDED_LEVELS_25DEC.csv", ["session", "book", "row", "sup_unique", "res_unique"])}
n = 0
with open(W / "x_slim.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(cols + ["sup_unique", "res_unique"])
    for r in read(DOCS / "195B_QUOTE_PATH_AUDIT_25DEC.csv", cols):
        if r["levels_px"]:
            w.writerow([r[c] for c in cols] + list(extra[(r["session"], r["book"], r["row"])])); n += 1
print(n, "purchases with levels")
