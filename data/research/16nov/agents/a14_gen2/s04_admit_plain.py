"""s04: every charter book admitted to the live account UNCONDITIONALLY, behind the c20 books (and, for reference, in
front). One variant per book. Baseline = the live account as it trades today."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import pandas as pd

lab = C.lab
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
base = C.base()
print("baseline:"); lab.summary(base, show=True)
df = lab.trades()
books = sorted(b for b in df[df.family.isin(C.FAM)].book.unique() if b not in C.DUP)
print(len(books), "distinct books (duplicates dropped:", sorted(C.DUP), ")")
rows = []
for b in books:
    r = C.row(C.acct(b), book=b)
    r2 = C.row(C.acct(b, first=True), book=b)
    by = r.pop("by_day"); r2.pop("by_day")
    rows.append(dict({"book": b}, **r, first_diff=r2["diff"], first_better=r2["better"], first_worse=r2["worse"],
                     **{k[5:]: v for k, v in by.items()}))
t = pd.DataFrame(rows).sort_values("diff", ascending=False)
print(t.to_string(index=False))
t.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_admit_plain.csv", index=False)
