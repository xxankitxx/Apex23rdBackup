"""s21: the arithmetic of a six-day test. If the change has NO effect, each day's difference (new - old) is as likely to
be a gain as a loss of the same size. With the sizes taken from the candidate's own in-sample normal-day differences
(drawn at random, signs flipped at random), how often does a no-effect change pass
  (a) docs/65's bar: sum > 0 and days better >= days worse
  (b) the red team's bar: exact one-sided sign-flip p <= 0.05 (and, c, the sum >= +30)
when the two accounts differ on 6, 5, 4 or 3 of the six days? And the docs/65 fallback (two tries)."""
import numpy as np

Z = np.load("placebo_days.npz", allow_pickle=True)
days = [str(d) for d in Z["days"]]
EXP = {"2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09"}
ni = [i for i, d in enumerate(days) if d not in EXP]
mag = np.abs((Z["cand"] - Z["base"])[ni])
mag = mag[mag > 1e-9]
print("sizes of the candidate's in-sample normal-day differences (points):", np.round(np.sort(mag), 1).tolist(), flush=True)
rng = np.random.default_rng(9)
N = 40000


def draw(k, scale=1.0):
    return rng.choice(mag, (N, k)) * rng.choice([-1.0, 1.0], (N, k)) * scale


def doc65(d):
    return (d.sum(1) > 0) & ((d > 0).sum(1) >= (d < 0).sum(1))


def sfp(d):
    k = d.shape[1]
    sig = ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1) * 2.0 - 1.0
    return ((d @ sig.T) >= d.sum(1)[:, None] - 1e-9).mean(1)


for k in (6, 5, 4, 3):
    d = draw(k)
    a = doc65(d)
    b = (d.sum(1) > 0) & (sfp(d) <= 0.05)
    c = b & (d.sum(1) >= 30)
    print(f"accounts differ on {k} of the six days: a no-effect change passes docs/65's bar {a.mean():.3f}; one-sided sign-flip p <= 0.05 {b.mean():.3f}; that and sum >= +30 {c.mean():.3f}; "
          f"smallest p the days can give {1 / 2 ** k:.4f}", flush=True)
lead, fill = draw(6, 0.4), draw(6)            # the leader's part (common to both accounts) and the filler's part
print(f"docs/65 with its fallback (whole change, else the main family alone): a no-effect change gets one of the two through {(doc65(lead + fill) | doc65(lead)).mean():.3f}")
print("\nwhat one-sided sign-flip p <= 0.05 means in days: all six better (1/64 = 0.016); or five better and one worse whose loss is the smallest of the six sizes (2/64 = 0.031) "
      "or the second smallest (3/64 = 0.047). Five differing days: all five better (1/32 = 0.031). Four or fewer differing days: cannot pass (1/16 = 0.0625).")
