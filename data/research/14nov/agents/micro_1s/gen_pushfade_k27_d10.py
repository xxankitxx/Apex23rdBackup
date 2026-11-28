"""micro_1s finalist candidate: push-count exhaustion fade, K = 27, read at minute ends, fill delayed 10 s (signal at i + 10, uses rows <= i); normal days only; champion ladder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pushlib
signals = pushlib.make(K=27, delay=10)
