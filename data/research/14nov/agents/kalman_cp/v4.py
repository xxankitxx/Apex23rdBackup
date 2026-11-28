"""pass 4 (found only, round-2 scouting): the pre-whitened CUSUM reversal, and a regime switch on the minute-scale
autocorrelation (follow CUSUM alarms when the tape trends, fade them when it mean-reverts)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import partial as P
import kcp

NOTE = "pass 4 scouting: whitened cflip, autocorrelation regime switch"
VARIANTS = {
    "cflipW_s15_k25_h6": P(kcp.sig_cusum_w, s=15, k=0.25, h=6.0, mode="flip"),
    "cflipW_s15_k25_h8": P(kcp.sig_cusum_w, s=15, k=0.25, h=8.0, mode="flip"),
    "vr_switch_h5": P(kcp.sig_vr, s=15, k=0.25, h=5.0, lo=-0.1, hi=0.0, mode="switch"),
    "vr_fade_h5": P(kcp.sig_vr, s=15, k=0.25, h=5.0, lo=-0.1, mode="fade"),
    "vr_follow_h5": P(kcp.sig_vr, s=15, k=0.25, h=5.0, hi=0.0, mode="follow"),
}
