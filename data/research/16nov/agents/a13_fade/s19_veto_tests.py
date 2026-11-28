"""s19: lab.veto_test (shuffle inside each day) on the own trades of the charter books for the scenario statements that
looked best in the tables. These are vetoes on SHADOW books' own trades, not on the live account. 8 tests."""
import common as C
from common import lab

tests = [
    ("thrust: refuse before 09:45", ["thr_sis", "thr_hw"], lambda r: r["w_mins_open"] < 30),
    ("thrust: refuse puts", ["thr_sis", "thr_hw"], lambda r: r["rr"] == "PE"),
    ("thrust: refuse when not on the VWAP side (vwap_side_with False)", ["thr_sis", "thr_hw"], lambda r: r["w_vwap_side_with"] == False),  # noqa: E712
    ("thrust: refuse when the hour did not move our way (dir60 <= 0)", ["thr_sis", "thr_hw"], lambda r: r["w_dir60"] <= 0),
    ("fade_switch: refuse outside 09:45-11:30", ["fade_switch"], lambda r: not (30 <= r["w_mins_open"] < 135)),
    ("fade_switch: refuse the FOLLOW kind", ["fade_switch"], lambda r: r["ep_type"] == "FOLLOW"),
    ("fade_switch: refuse on expiry days", ["fade_switch"], lambda r: bool(r["expiry_day"])),
    ("straddle_spike: refuse 13:00-14:15", ["straddle_spike"], lambda r: 225 <= r["w_mins_open"] < 300),
    ("premium_momentum: refuse puts", ["premium_momentum"], lambda r: r["rr"] == "PE"),
]
for name, books, f in tests:
    print("\n" + name)
    lab.veto_test(f, books=books, n_perm=2000)
print("\ntests:", len(tests))
