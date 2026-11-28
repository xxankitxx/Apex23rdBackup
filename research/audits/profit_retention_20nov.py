"""Fixed PR5 experiment; discovery evidence, never a promotion certificate.

Actual strategy classes, next-second ask/bid fills, all-in whole lots. Fastlab
lacks OI and parts of the live engine; comparisons are paired research replays.
Restore raw recorded option ages instead of fastlab's synthetic 0.5 s ages.
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from apex import fastlab as FL

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/research/shadow_review_20nov"


def restore_ages(D, L):
    rows, ages = [], []
    for path in sorted((ROOT / "data/research/ds_v2").glob(D["day"] + "*.npz")):
        with np.load(path, allow_pickle=True) as z:
            if z["t"].ndim != 1 or not len(z["t"]) or z["opt"].ndim != 4:
                continue
            a = np.full((len(z["t"]), len(L.col)), 9e9)
            for k, strike in enumerate(z["strikes"]):
                for c, side in enumerate(("CE", "PE")):
                    a[:, L.col[(int(strike), side)]] = z["age"][:, k, c]
            rows.extend(z["t"].astype(float))
            ages.append(a)
    order = np.argsort(rows, kind="stable")
    times, age = np.asarray(rows)[order], np.concatenate(ages)[order]
    ix = np.searchsorted(times, L.T, side="right") - 1
    valid = ix >= 0
    safe = np.maximum(ix, 0)
    age = age[safe] + (L.T - times[safe])[:, None]
    age[~valid] = 9e9
    # fastlab's execution checks <9e9, so reject stale quotes there too.
    age[(age < 0) | (age > 5) | ~np.isfinite(age)] = 9e9
    L.age[:, :len(L.col)] = age


def capital(trades, friction=0):
    cash = 100000.
    for t in trades:
        cash += int(cash // (65 * t["e"])) * 65 * (t["x"] - t["e"] * (1 + friction))
    return round((cash / 100000 - 1) * 100, 4)


def replay_day(day):
    D = FL.load_day(day)
    L = FL.live_day(D)
    restore_ages(D, L)
    row = {"day": day, "expiry": bool(L.dte0)}
    for name in ("c20_9y", "c20_9y_pr5"):
        tr = FL.play(D, L, name)
        row[name] = {"n": len(tr), "return": capital(tr), "stress50bp": capital(tr, .005),
                     "stale_exits": sum(t["stale_exit"] for t in tr), "trades": tr}
    return row


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"status": "discovery_only", "parameters": {"arm": .05, "keep": .6, "tau": 20},
              "limitations": ["OI veto unavailable", "not Conductor pool replay", "historical selection bias",
                              "fees represented only by sensitivity", "forced stale day-end fills flagged"], "days": []}
    with ProcessPoolExecutor(max_workers=3) as executor:
        for row in executor.map(replay_day, [d for d in FL.days() if d <= "2026-11-20"]):
            result["days"].append(row)
            (OUT / "profit_retention.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(row["day"], "EXP" if row["expiry"] else "NORMAL", [(n, row[n]["n"], row[n]["return"]) for n in ("c20_9y", "c20_9y_pr5")], flush=True)


if __name__ == "__main__":
    main()
