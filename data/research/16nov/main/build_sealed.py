"""The six sealed sessions, built ONLY when the candidate system is frozen (main session; no agent runs this).

Reads the full-engine runs data/replay/batch/hold17_<day> (the frozen code of 16 Nov 17:24: new pool, tiers, take-over;
every book) and writes main/sealed_books_by_day.pkl in the test bench's format. Refuses a run that did not finish
cleanly. usage: build_sealed.py [prefix] [--partial]"""
import json
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.dirname(HERE))
import build_dataset as bd  # noqa: E402
from apex import config  # noqa: E402

SEALED = ["2026-10-22", "2026-10-23", "2026-10-28", "2026-10-30", "2026-11-02", "2026-11-05"]


def main():
    prefix = next((a for a in sys.argv[1:] if not a.startswith("--")), "hold17")
    out, missing = {}, []
    for day in SEALED:
        run = os.path.join(ROOT, "data", "replay", "batch", f"{prefix}_{day}")
        try:
            man = json.load(open(os.path.join(run, "manifest.json"), encoding="utf-8"))
        except (OSError, ValueError):
            man = {}
        if man.get("status") != "ok":
            missing.append(day)
            continue
        books = json.load(open(os.path.join(run, "paper", f"{day}.json"), encoding="utf-8"))
        out[day] = {}
        for name, b in books.items():
            if not isinstance(b, dict) or "trades" not in b:
                continue
            fam = bd.family(name, config.VARIANTS.get(name, {})) if name != "RAW" else "raw"
            out[day][name] = {"trades": [{k: t.get(k) for k in bd.KEEP if k in t} for t in b.get("trades") or []
                                         if t.get("exit") is not None and t.get("entry") is not None and t.get("t_in") is not None],
                              "capital": b.get("capital"), "family": fam}
        print(day, "books", len(out[day]), "trades", sum(len(v["trades"]) for v in out[day].values()))
    if missing:
        print("NOT READY:", missing)
        if "--partial" not in sys.argv:
            return 1
    with open(os.path.join(HERE, "sealed_books_by_day.pkl"), "wb") as fh:
        pickle.dump(out, fh, protocol=4)
    print("sealed set written:", len(out), "sessions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
