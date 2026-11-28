"""s11: every table the other scripts printed, in one text file (out_all_tables.txt), in the order they are quoted.
Script output only: nothing is computed or edited here."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = [
    ("s00_check.py", None, "the 12 fast days (run again to print; not saved)"),
    ("s01_base.py", "out_s01.txt", "the four ideas at their first settings: every trade, per-idea line, pooled behind the live pool"),
    ("s02_signals.py A", "out_s02_A.txt", "signal study, idea A (failed break of the day's extreme)"),
    ("s02_signals.py A2", "out_s02_A2.txt", "signal study, failed break of a rolling 30/60/120-minute range"),
    ("s02_signals.py A3", "out_s02_A3.txt", "signal study, the loosenings the older sessions support, and D with efficiency < 0.10"),
    ("s02_signals.py B", "out_s02_B.txt", "signal study, idea B (stretched from the session average, stalled)"),
    ("s02_signals.py C", "out_s02_C.txt", "signal study, idea C (previous-day level rejection)"),
    ("s02_signals.py D", "out_s02_D.txt", "signal study, idea D (exhaustion, two lower highs)"),
    ("s03_gates.py", "out_s03.txt", "five range-state gates on nine event sets"),
    ("s04_exits.py A", "out_s04_A.txt", "idea A through lab.play_class, five exit sets, and pooled"),
    ("s04_exits.py A8", "out_s04_A8.txt", "30-minute-range failed break, five exit sets, and pooled"),
    ("s04_exits.py B", "out_s04_B.txt", "idea B, five exit sets, and pooled"),
    ("s04_exits.py C", "out_s04_C.txt", "idea C, five exit sets, and pooled"),
    ("s04_exits.py D", "out_s04_D.txt", "idea D, five exit sets, and pooled"),
    ("s06_after_loss.py", "out_s06.txt", "pooled only after the account's last trade lost"),
    ("s05_history.py report", "out_s05_report.txt", "older sessions (2 Dec 2024 - 16 Oct 2026), the five detectors"),
    ("s05_history.py report 2", "out_s05_report2.txt", "older sessions, loosenings of the failed break"),
    ("s09_hist_exits.py", "out_s09.txt", "older sessions, eight plain exit sets on the failed break"),
    ("s07_final.py", "out_s07.txt", "the hand-over class rev_fbreak.Strategy: trades, pooled behind and ahead, levels check, by quarter"),
    ("s08_spot_check.py", "out_s08.txt", "the recorded spot panel against the forward"),
    ("s10_check_official.py", "out_s10.txt", "the hand-over class through lab.play with a fresh live_day: identical trades"),
]
with open(os.path.join(HERE, "out_all_tables.txt"), "w", encoding="utf-8") as out:
    for script, fn, what in PARTS:
        out.write("=" * 110 + f"\n{script}: {what}\n" + "=" * 110 + "\n")
        if fn and os.path.exists(os.path.join(HERE, fn)):
            out.write(open(os.path.join(HERE, fn), encoding="utf-8", errors="replace").read().rstrip() + "\n\n")
        else:
            out.write("(no saved output)\n\n")
print("written", os.path.join(HERE, "out_all_tables.txt"))
