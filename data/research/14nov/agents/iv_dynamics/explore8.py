import numpy as np, pandas as pd
exec(open("explore6.py").read().split("rows = []")[0])          # reuse A, screen()
F = A.c_em * np.sqrt(252) / A.c_rv20
A["Fl"] = F
A["imp15"] = A.o_iv / 100 * F * np.sqrt(15 / (252 * 375.0))
A["rvr"] = A.f_rv15 / A.imp15
A["ivrel"] = A.o_iv15 / A.o_iv.clip(lower=5) * 100 - (-0.025 - 0.00426 * A.f_mom15) / A.o_iv.clip(lower=5) * 100
print(A[["rvr", "imp15", "f_rv15", "ivrel"]].describe().round(2).to_string())
rows = []
A["_one"] = 1.0
def gate(name, mask):
    A["_g"] = np.where(mask, 1.0, -1.0)
    r = screen("z30", 0.40, "_g", 0.5, "cont")
    rows.append(dict(name=name, **r))
ivx = A.ivx15
gate("control z30>=.4", np.ones(len(A), bool))
gate("ivx15>=.1", ivx >= 0.1)
for r_ in (0.30, 0.37, 0.46):
    gate(f"rvr>={r_}", A.rvr >= r_)
    gate(f"rvr>={r_} & ivx>=.1", (A.rvr >= r_) & (ivx >= 0.1))
    gate(f"rvr<{r_}", A.rvr < r_)
gate("ivrel>=1%", A.ivrel >= 1.0)
gate("ivx>=.1 & before 12:15", (ivx >= 0.1) & (A.minute < 180))
gate("ivx>=.1 & 12:15-14:15", (ivx >= 0.1) & (A.minute >= 180) & (A.minute < 300))
gate("control before 12:15", A.minute < 180)
gate("control 12:15-14:15", (A.minute >= 180) & (A.minute < 300))
R = pd.DataFrame(rows); pd.set_option("display.width", 200); print(R.to_string())
