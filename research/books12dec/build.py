"""12 Dec 2026 (owner: "of all the taped data for all days, which books were the most profitable and which
combination of books (as conductor) was the most profitable"). One table of every book's closed trades on every
counted day. No replay is run.

  replay  21 Oct - 27 Nov, 26 days: data/replay/batch/today28_<day> (doc 119: the 28 Nov code on every counted tape,
          every book ran every day; 19 Oct is quarantined there and left out here too)
  live    30 Nov - 11 Dec, 10 days: data/paper/<day>.json, what each book did with live fills
  noise_brk did not exist before 2 Dec: on earlier days its trades are the real book stepped over the recorded
  second rows (research/winners/out/noise_fl.pkl, apex.fastlab.play), not the full engine.

    py -3.13 research/books12dec/build.py   -> out/trades.pkl"""
import glob
import json
import os
import pickle
import sys

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
from apex.engine import agree as AG                                        # noqa: E402
import system_report as SR                                                 # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
KEEP = ("key", "strike", "rr", "expiry", "trigger_t", "t_in", "t_out", "time_in", "time_out", "entry", "exit", "qty", "ret_pct",
        "pnl_rs", "reason", "why", "ep_type", "delta_in", "weather_trig", "hold_s")


def day_files():
    R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
    out = [(d, "replay", os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json"))
           for d in sorted(R["days"]) if d != "2026-10-19"]
    last = out[-1][0]
    out += [(os.path.basename(p)[:10], "live", p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))
            if os.path.basename(p)[:10] > last]
    return out


def main():
    fl = pickle.load(open(os.path.join(SR.OUT, "noise_fl.pkl"), "rb"))
    days = {}
    for d, src, p in day_files():
        J = json.load(open(p, encoding="utf-8"))
        books = {}
        for b, x in J.items():
            if not isinstance(x, dict) or "trades" not in x or not AG.is_voice(b):
                continue
            tr = [{k: t.get(k) for k in KEEP if k in t} for t in x["trades"]
                  if t.get("exit") is not None and t.get("rr") in ("CE", "PE") and t.get("ret_pct") is not None and t.get("t_in")]
            books[b] = sorted(tr, key=lambda t: t["t_in"])
        if "noise_brk" not in J:
            exp = next((t.get("expiry") for tr in books.values() for t in tr if t.get("expiry")), None)
            books["noise_brk"] = SR.noise_trades(d, fl, exp) if exp else []
        days[d] = {"src": src, "books": books}
        print(d, src, len(books), sum(len(v) for v in books.values()))
    pickle.dump(days, open(os.path.join(OUT, "trades.pkl"), "wb"))


if __name__ == "__main__":
    main()
