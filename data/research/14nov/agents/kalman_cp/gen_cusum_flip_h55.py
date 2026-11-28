"""CUSUM drift reversal, threshold 5.5 (kalman_cp finalist 3: the plateau neighbour of gen_cusum_flip.py, judged as a
robustness check, not to choose between them). Same rule as gen_cusum_flip.py with h = 5.5."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kcp


def signals(ctx):
    return kcp.sig_cusum(ctx, s=15, k=0.25, h=5.5, mode="flip")
