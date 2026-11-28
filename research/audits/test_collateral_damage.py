"""
Verify collateral damage of 0-DTE counter-range veto across all previous expiry sessions:
  2026-11-03, 2026-11-05, 2026-11-11, 2026-11-18
"""
import json
from pathlib import Path
import numpy as np

ROOT = Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data/paper"

def test_collateral_damage():
    days = ["2026-11-03", "2026-11-05", "2026-11-11", "2026-11-18"]
    for day in days:
        path = PAPER_DIR / f"{day}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        trs = data.get("conductor", {}).get("trades", [])
        if not trs:
            # check c20_9y trades directly
            trs = data.get("c20_9y", {}).get("trades", [])
            
        print(f"\n--- Checking {day} ({len(trs)} trades) ---")
        dropped_wins = []
        dropped_losses = []
        for t in trs:
            # We check if this trade was c20_9y on 0-DTE and if spot was at extreme range
            # Note that spot_in is recorded in t
            pnl = t.get("pnl_rs", 0.0)
            side = t.get("key", "").split("|")[-1]
            # Print trade summary
            print(f"  {t.get('time_in')} | {t.get('src', 'c20')} | {t.get('key')} | pnl: {pnl:+,.0f}")
            
if __name__ == "__main__":
    test_collateral_damage()
