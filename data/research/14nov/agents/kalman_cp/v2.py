"""pass 2: plateaus around the pass-1 leaders (Kalman trend start on normal days, CUSUM alarms on expiry days,
CUSUM-confirmed fade), plus one momentum control (Kalman crossing without the 'start' condition)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import partial as P
import kcp

NOTE = "pass 2 plateau scan, default exits"
VARIANTS = {
    "kts_s15_tau40_h16": P(kcp.sig_kts, s=15, tau=40, h=1.6),
    "kts_s15_tau40_h20": P(kcp.sig_kts, s=15, tau=40, h=2.0),
    "kts_s15_tau40_h23": P(kcp.sig_kts, s=15, tau=40, h=2.3),
    "kts_s15_tau30_h18": P(kcp.sig_kts, s=15, tau=30, h=1.8),
    "kts_s15_tau60_h18": P(kcp.sig_kts, s=15, tau=60, h=1.8),
    "kcross_s15_tau40_h18": P(kcp.sig_kts, s=15, tau=40, h=1.8, start=False),
    "cts_s15_k25_h4": P(kcp.sig_cusum, s=15, k=0.25, h=4.0, mode="all"),
    "cts_s15_k25_h6": P(kcp.sig_cusum, s=15, k=0.25, h=6.0, mode="all"),
    "cts_s15_k50_h3": P(kcp.sig_cusum, s=15, k=0.5, h=3.0, mode="all"),
    "cts_s30_k25_h5": P(kcp.sig_cusum, s=30, k=0.25, h=5.0, mode="all"),
    "cflip_s15_k25_h4": P(kcp.sig_cusum, s=15, k=0.25, h=4.0, mode="flip"),
    "cflip_s15_k25_h6": P(kcp.sig_cusum, s=15, k=0.25, h=6.0, mode="flip"),
    "crev_W20_z05_h3": P(kcp.sig_crev, W=1200, z0=0.5, s=15, k=0.25, h=3.0),
    "crev_W20_z06_h2": P(kcp.sig_crev, W=1200, z0=0.6, s=15, k=0.25, h=2.0),
    "crev_W20_z06_h4": P(kcp.sig_crev, W=1200, z0=0.6, s=15, k=0.25, h=4.0),
}
