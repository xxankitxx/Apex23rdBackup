"""Round-2 proposal, FOUND only (no judged / window look; those were spent on F1-F3): the SPARSE council, only the
rare streams (orbL then f3rt on normal days, f3rt on expiry days), 09:45-13:00."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import t1_found as T1
N = [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00")]; E = [("f3rt", "09:45", "13:00")]
R = T1.run("sparse_orbL_f3rt_found", N, E, None, note="round-2 proposal, found only"); T1.show(R)
R.to_csv(os.path.join(HERE, "t4_sparse_found.csv"), index=False)
