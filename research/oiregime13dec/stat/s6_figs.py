"""Figures for findings.md: the event study around retrospective trend onsets and the lead-lag profile.

    py -3.13 research/oiregime13dec/stat/s6_figs.py     (needs the *_held.csv files of s3b)
"""
from lib import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

PA = pd.read_csv(os.path.join(HERE, "s3b_B1paths_held.csv")); PA = PA[PA.kind == "normal"]
vs = ["pcr_oi", "loi_p", "loi_c", "mi_net", "mp", "wpnl_imb"]
fig, ax = plt.subplots(2, 3, figsize=(13, 6.5), sharex=True)
for a, v in zip(ax.ravel(), vs):
    for ser, ls in (("raw", "--"), ("residual", "-")):
        for smp, col in (("disc", "#1f4e79"), ("held", "#c55a11")):
            g = PA[(PA["var"] == v) & (PA.series == ser) & (PA["sample"] == smp)].sort_values("k")
            a.plot(g.k, g["mean"], ls, color=col, marker="o", ms=3, label=f"{ser}, {'discovery' if smp == 'disc' else 'held-back'}")
    a.axvline(0, color="k", lw=0.8); a.axhline(0, color="grey", lw=0.5); a.set_title(v, fontsize=10)
ax[0, 0].legend(fontsize=7); [a.set_xlabel("minutes from the trend onset (pivot)") for a in ax[1]]
fig.suptitle("Normal days: OI-money series around a retrospective trend onset, signed by the trend, change since -30 min\n(units: sd of that series' 30-minute change; residual = the index's own last 11 minutes taken out)", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_event_study.png"), dpi=130)

B4 = pd.read_csv(os.path.join(HERE, "s3b_B4_held.csv")); B4 = B4[(B4.kind == "normal") & (B4.series == "raw")]
ks = list(range(-6, 7)); cs = [f"c{k:+d}" for k in ks]
vs = ["pcr_oi", "loi_p", "loi_c", "mi_net", "mp", "cc", "lfoi", "basis"]
fig, ax = plt.subplots(2, 4, figsize=(15, 6), sharey=True)
for a, v in zip(ax.ravel(), vs):
    for smp, col, off in (("disc", "#1f4e79", -0.2), ("held", "#c55a11", 0.2)):
        r = B4[(B4["var"] == v) & (B4["sample"] == smp)]
        if len(r): a.bar(np.array(ks) * 5 + off * 5, r[cs].values[0], width=1.8, color=col, label="discovery" if smp == "disc" else "held-back")
    a.axvline(0, color="k", lw=0.8); a.axhline(0, color="grey", lw=0.5); a.set_title(v, fontsize=10)
ax[0, 0].legend(fontsize=7); [a.set_xlabel("index change is this many minutes LATER than the OI change") for a in ax[1]]
fig.suptitle("Normal days: correlation of the 5-minute change of an OI series with the 5-minute change of the index, by lead/lag (mean of per-day correlations)\nleft of zero = the index moved first; right of zero = the OI series moved first", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_lead_lag.png"), dpi=130)
print("figures written")
