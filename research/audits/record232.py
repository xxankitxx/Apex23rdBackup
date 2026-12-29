"""Extract a bounded summary from saved ledgers. No tick readers or strategy calls.

Run from the repository root with python -B -m research.audits.record232 2026-12-29
"""
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
import argparse
import json

from apex.conductor.evolution_evidence import _clock, _journal, IST
from apex.conductor.evolution_sr import compare


def records(base, day):
    start = datetime.combine(date.fromisoformat(day), datetime.min.time(), tzinfo=IST).timestamp()
    paper = base / "paper" / f"conductor_{day}.jsonl"
    out = dict(issues=[], detail={}, metrics=[])
    trades = _journal(paper, start, out)
    exits = [{"source": v["book"], "entry_ist": v["time"], "exit_ist": _clock(v["exit"]) if v["exit"] else None,
              "net_rs": v["net"], "basis": v.get("fill_basis")} for v in trades.values()]
    sr = compare(base, day)
    ledgers = [paper] + [base/"evidence"/(n+day+".jsonl") for n in ("sr-paper-", "sr-paper-weighted-")]
    return dict(day=day, source_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in ledgers if p.is_file()},
                pair=exits, pair_issues=out["issues"], journal=out["detail"]["funnel"],
                sr_closes={k:{a:v[a] for a in ("signals","skipped","wins","losses","closes",
                           "fees_rs","observed_sold_rs","observer")} for k,v in sr["books"].items()},
                sr_comparison_eligible=sr["eligible"], sr_issues=sr["issues"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("day", type=date.fromisoformat)
    p.add_argument("--data", type=Path, default=Path("data"))
    a = p.parse_args()
    print(json.dumps(records(a.data, a.day.isoformat()), indent=2, ensure_ascii=False, allow_nan=False))
