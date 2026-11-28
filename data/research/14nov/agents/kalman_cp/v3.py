"""pass 3: plateau of the CUSUM drift-reversal (cflip) around h=6 in h and k, the Kalman start at tau=50, and the
union of the two drift-reversal detectors in one book."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import partial as P
import kcp

NOTE = "pass 3 drift-reversal plateau + union, default exits"
VARIANTS = {
    "cflip_s15_k25_h55": P(kcp.sig_cusum, s=15, k=0.25, h=5.5, mode="flip"),
    "cflip_s15_k25_h7": P(kcp.sig_cusum, s=15, k=0.25, h=7.0, mode="flip"),
    "cflip_s15_k15_h6": P(kcp.sig_cusum, s=15, k=0.15, h=6.0, mode="flip"),
    "cflip_s15_k35_h6": P(kcp.sig_cusum, s=15, k=0.35, h=6.0, mode="flip"),
    "kts_s15_tau50_h20": P(kcp.sig_kts, s=15, tau=50, h=2.0),
    "union_kts40h20_cflip6": P(kcp.sig_union, parts=(P(kcp.sig_kts, s=15, tau=40, h=2.0), P(kcp.sig_cusum, s=15, k=0.25, h=6.0, mode="flip"))),
}
