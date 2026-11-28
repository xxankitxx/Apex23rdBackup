"""micro_1s finalist candidate: push-count exhaustion fade, K = 27 distinct net new-60-s highs in 15 min, read at minute ends, no delay (normal days only; champion ladder)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pushlib
signals = pushlib.make(K=27, delay=0)
