"""pass 1: one representative point per family on the found split (champion's exit ladder)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import partial as P
import kcp

NOTE = "pass 1 family scan, default exits"
VARIANTS = {
    "ref_fade20_z06": P(kcp.sig_fade_ref, W=1200, z0=0.6),
    "ref_fade20_z04": P(kcp.sig_fade_ref, W=1200, z0=0.4),
    "kts_s15_tau40_h13": P(kcp.sig_kts, s=15, tau=40, h=1.3),
    "kts_s15_tau40_h18": P(kcp.sig_kts, s=15, tau=40, h=1.8),
    "kts_s15_tau120_h13": P(kcp.sig_kts, s=15, tau=120, h=1.3),
    "cts_s15_k25_h5": P(kcp.sig_cusum, s=15, k=0.25, h=5.0, mode="all"),
    "cts_s60_k25_h4": P(kcp.sig_cusum, s=60, k=0.25, h=4.0, mode="all"),
    "cflip_s15_k25_h5": P(kcp.sig_cusum, s=15, k=0.25, h=5.0, mode="flip"),
    "cflip_s15_k25_h8": P(kcp.sig_cusum, s=15, k=0.25, h=8.0, mode="flip"),
    "cflip_s60_k25_h4": P(kcp.sig_cusum, s=60, k=0.25, h=4.0, mode="flip"),
    "crev_W20_z04_h3": P(kcp.sig_crev, W=1200, z0=0.4, s=15, k=0.25, h=3.0),
    "crev_W20_z06_h3": P(kcp.sig_crev, W=1200, z0=0.6, s=15, k=0.25, h=3.0),
    "crev_W20_z04_h5": P(kcp.sig_crev, W=1200, z0=0.4, s=15, k=0.25, h=5.0),
    "crev_W60_z07_h3": P(kcp.sig_crev, W=3600, z0=0.7, s=15, k=0.25, h=3.0, amax=1800),
    "krev_W20_z04_tau20_h13": P(kcp.sig_crev, W=1200, z0=0.4, s=15, det="kalman", tau=20, h=1.3),
    "bflip_s30_lam60_h2": P(kcp.sig_bflip, s=30, lam=60.0, h=2.0, mode="flip"),
    "bstart_s30_lam60_h2": P(kcp.sig_bflip, s=30, lam=60.0, h=2.0, mode="start"),
}
