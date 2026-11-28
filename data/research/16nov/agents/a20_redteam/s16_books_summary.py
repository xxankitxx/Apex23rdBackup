"""s16: the chance bar for admitting a book in a scenario: random (book, one-item scenario) picks on the real
photographs (s10 B) against the same picks with the scenario flags re-dealt inside each day (s10 C)."""
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
A = pd.read_csv("books_unconditional.csv")
for part, lab_ in (("B", "REAL photographs"), ("C", "CHANCE (scenario flags re-dealt among the book's own trades inside each day)")):
    R = pd.read_csv(f"books_scenario_{part}.csv")
    R = R.merge(A[["book", "sum_diff"]].rename(columns={"sum_diff": "uncond"}), on="book")
    R["vs_uncond"] = R.sum_diff - R.uncond
    print(f"\n=== {lab_}: {len(R)} random picks (a random book with 20+ trades on 6+ days, a random item, a random cut) ===")
    print("   account gain over today's account (13 days): quantiles", R.sum_diff.quantile([.05, .25, .5, .75, .9, .95, .99, 1]).round(1).to_dict())
    print(f"   share that raise the account {float((R.sum_diff > 0).mean()):.3f}; share that pass the brief's admission bar {float(R.bar.mean()):.3f}; "
          f"share where the scenario beats admitting the same book with no scenario {float((R.vs_uncond > 0).mean()):.3f} (median change {R.vs_uncond.median():+.1f})")
    print(f"   chance of passing docs/65's bar on six normal days {R.pass6_doc65.mean():.3f}; with one-sided sign-flip p <= 0.05 {R.pass6_signflip.mean():.3f}")
    q = R.sum_diff.quantile(.99)
    top = R[R.sum_diff >= q]
    print(f"   best 1 % (gain >= {q:+.1f}): median gain {top.sum_diff.median():+.1f}; better/worse days median {top.better.median():.0f}/{top.worse.median():.0f}; "
          f"without the best day median {top.wo_best.median():+.1f}; pass the admission bar {float(top.bar.mean()):.2f}; trades taken median {top.taken.median():.0f}")
    rng = np.random.default_rng(2)
    sd, bar = R.sum_diff.to_numpy(), R.bar.to_numpy()
    for n in (20, 50, 100, 200, 500):
        ix = rng.integers(0, len(R), (4000, n))
        print(f"   an agent who tries {n:3d} random book-scenario picks: best gain median {np.median(sd[ix].max(1)):+7.1f}, 95th pct {np.quantile(sd[ix].max(1), .95):+7.1f}; "
              f"finds at least one passing the admission bar with probability {float(bar[ix].max(1).mean()):.3f}")
    if part == "B":
        print("   by family: share passing the bar", R.groupby("family").bar.agg(["size", "mean"]).round(3).to_dict("index"))
        print("   top 10 real picks:")
        print(R.sort_values("sum_diff", ascending=False).head(10)[["book", "col", "op", "val", "admitted_own", "sum_diff", "better", "worse", "wo_best", "taken", "taken_days", "normal_diff", "last5_diff", "bar"]].to_string(index=False))
print("\nunconditional, for reference (s10 A): share of 111 books raising the account", round(float((A.sum_diff > 0).mean()), 3), "; passing the admission bar", round(float(A.bar.mean()), 3),
      "; gain quantiles", A.sum_diff.quantile([.5, .9, .95, .99, 1]).round(1).to_dict())
