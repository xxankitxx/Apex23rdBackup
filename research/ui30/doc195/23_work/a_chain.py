# Part A: do hold, break and waiting add up to one?
from lib23 import *
from fractions import Fraction as F
import random
random.seed(23)
# 1. exact: hazards as fractions, three parts of each step add to one, up to 90 steps
worst = 0
for _ in range(1000):
    K = random.randint(1, 90); S = F(1); H = B = F(0)
    for k in range(K):
        a, b, c = [random.randint(0, 50) for _ in range(2)] + [random.randint(1, 50)]
        t = a + b + c; hH, hB, hW = F(a, t), F(b, t), F(c, t)
        H += S * hH; B += S * hB; S *= hW
    worst = max(worst, abs(H + B + S - 1))
print("exact chains: largest distance from 1 =", worst)
# 2. the same with softmax(eta_H, eta_B, 0) in ordinary computer numbers
g = np.random.default_rng(23); worst = 0.0
for _ in range(1000):
    K = g.integers(1, 91); e = np.c_[g.normal(-2, 2, (K, 2)), np.zeros(K)]
    h = np.exp(e - e.max(1, keepdims=True)); h /= h.sum(1, keepdims=True)
    S = np.r_[1, np.cumprod(h[:, 2])]
    worst = max(worst, abs((S[:-1] * h[:, 0]).sum() + (S[:-1] * h[:, 1]).sum() + S[-1] - 1))
print("softmax chains: largest distance from 1 = %.1e" % worst)
# 3. with a fourth ending, a feed gap (the document wants it as its own state)
K = 90; hH, hB, hG = .03, .025, .004; S = 1; H = B = G = 0.
for k in range(K):
    H += S * hH; B += S * hB; G += S * hG; S *= 1 - hH - hB - hG
print("with a feed-gap state of 0.4 %% a second: hold %.3f + break %.3f + waiting %.3f = %.3f, missing %.3f = gap" % (H, B, S, H + B + S, G))
