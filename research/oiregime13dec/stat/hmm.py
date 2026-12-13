"""Diagonal-covariance Gaussian hidden Markov model with a sticky prior, several sequences, missing values allowed.
Own code (hmmlearn is not installed). fit() = EM; filt() = forward (causal) probabilities; loglik() per sequence.
"""
import numpy as np


class GHMM:
    def __init__(self, K, sticky=0.0, seed=0, n_iter=60, tol=1e-4, min_var=1e-3):
        self.K, self.sticky, self.seed, self.n_iter, self.tol, self.min_var = K, sticky, seed, n_iter, tol, min_var

    def _logb(self, X):
        # log N(x | mu_k, diag var_k); NaN coordinates are skipped (treated as missing)
        d = X[:, None, :] - self.mu[None]
        ll = -0.5 * (d * d / self.var[None] + np.log(2 * np.pi * self.var[None]))
        return np.where(np.isfinite(ll), ll, 0.0).sum(2)

    def _forward(self, lb):
        T, K = lb.shape
        al = np.zeros((T, K)); c = np.zeros(T)
        mx = lb.max(1, keepdims=True); b = np.exp(lb - mx)
        a = self.pi * b[0]; c[0] = a.sum(); al[0] = a / c[0]
        A = self.A
        for t in range(1, T):
            a = (al[t - 1] @ A) * b[t]; c[t] = a.sum(); al[t] = a / c[t]
        return al, c, b, (np.log(c) + mx[:, 0]).sum()

    def _fb(self, lb):
        al, c, b, ll = self._forward(lb)
        T, K = lb.shape
        be = np.ones((T, K)); A = self.A
        xi = np.zeros((K, K))
        for t in range(T - 2, -1, -1):
            v = b[t + 1] * be[t + 1] / c[t + 1]
            xi += al[t][:, None] * A * v[None]
            be[t] = A @ v
        g = al * be
        g /= g.sum(1, keepdims=True)
        return g, xi, ll

    def fit(self, seqs):
        rng = np.random.default_rng(self.seed)
        X = np.vstack(seqs); K, D = self.K, X.shape[1]
        Xf = np.where(np.isfinite(X), X, np.nanmean(X, 0))
        # k-means++-like start
        from sklearn.cluster import KMeans
        km = KMeans(K, n_init=3, random_state=self.seed).fit(Xf)
        self.mu = km.cluster_centers_.copy()
        self.var = np.stack([Xf[km.labels_ == k].var(0) + self.min_var if (km.labels_ == k).sum() > 1 else Xf.var(0) for k in range(K)])
        self.A = np.full((K, K), 0.05 / max(K - 1, 1)); np.fill_diagonal(self.A, 0.95)
        if K == 1: self.A[:] = 1.0
        self.pi = np.full(K, 1.0 / K)
        prev = -np.inf
        for it in range(self.n_iter):
            G, XI, LL, P0 = [], np.zeros((K, K)), 0.0, np.zeros(K)
            for s in seqs:
                g, xi, ll = self._fb(self._logb(s)); G.append(g); XI += xi; LL += ll; P0 += g[0]
            G = np.vstack(G)
            XI += self.sticky * np.eye(K)
            self.A = XI / XI.sum(1, keepdims=True)
            self.pi = (P0 + 1e-3) / (P0 + 1e-3).sum()
            ok = np.isfinite(X)
            W = G[:, :, None] * ok[:, None, :]
            sw = W.sum(0) + 1e-9
            self.mu = (W * Xf[:, None, :]).sum(0) / sw
            self.var = (W * (Xf[:, None, :] - self.mu[None]) ** 2).sum(0) / sw + self.min_var
            if LL - prev < self.tol * abs(LL): break
            prev = LL
        self.ll_ = LL
        return self

    def loglik(self, seqs):
        return np.array([self._forward(self._logb(s))[3] for s in seqs])

    def filt(self, s):
        return self._forward(self._logb(s))[0]

    def smooth(self, s):
        return self._fb(self._logb(s))[0]
