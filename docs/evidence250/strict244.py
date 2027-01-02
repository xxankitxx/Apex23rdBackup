"""Revised Doc 244 audit. strict244.txt preserves the original Doc 250 output.

The fixed halves end on 8 and 30 December. The two subsequent sessions
available at the time of Doc 250 are reported separately, including January.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from research.fewest30dec import count

SESSIONS_AFTER = ("2026-12-31", "2027-01-01")


def main():
    sessions = [*count.days, *SESSIONS_AFTER]
    count.report_split(count.load(sessions), sessions)


if __name__ == "__main__":
    main()
