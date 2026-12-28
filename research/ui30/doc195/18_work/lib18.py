"""Shared pieces for part 18. First lines keep the laptop free. numpy only (pandas and scipy are slow to load today)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np, time, sys, csv, math
R = 'D:/ApexOptions/'; D = R + 'docs/'; H = R + 'research/ui30/doc195/18_work/'
SPLIT = '2026-12-01'

def design(X, Z):
    m, s = X.mean(0), X.std(0); s = np.where(s < 1e-8, 1., s)
    f = lambda A: np.c_[np.ones(len(A)), np.clip((A - m) / s, -5, 5)]
    return f(X), f(Z)

def fit(X, y, Z, lam=10., w=None):
    """Ridge-logistic, columns scaled on the teaching rows and cut at 5 sd, penalty lam/2*sum(b^2) on all but the constant."""
    A, B = design(X, Z); k = A.shape[1]
    pen = np.r_[0., np.full(k - 1, lam)] if np.isscalar(lam) else np.r_[0., lam]
    I = np.diag(pen); b = np.zeros(k); w = np.ones(len(y)) if w is None else w
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30))); h = w * p * (1 - p)
        st = np.linalg.solve((A.T * h) @ A + I, A.T @ (w * (p - y)) + I @ b); b = b - st
        if np.abs(st).max() < 1e-8: break
    return 1 / (1 + np.exp(-np.clip(B @ b, -30, 30))), b

def byday(delta, days):
    u, ix = np.unique(days, return_inverse=True)
    return np.bincount(ix, delta) / np.bincount(ix)

def boot(d, n=10000, seed=18):
    r = np.random.default_rng(seed); return r.choice(d, (n, len(d))).mean(1)

def rng95(x): return np.round(np.quantile(x, [.025, .975]), 5)

def load():
    z = np.load(H + 'tables.npz', allow_pickle=False); return {k: z[k] for k in z.files}
