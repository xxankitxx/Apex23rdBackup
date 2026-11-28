"""r2_iv_clock_greeks finalist F1: the CHAMPION's own entries (work/gen_champion.py) with the strike chosen by greeks
and the IV clock on NORMAL days (expiry days unchanged: the champion's own dt 0.65).
At the signal second i, among the harness's candidate strikes with model |delta| in [0.52, 0.85] and minute history,
take the one with the largest expected carry per unit delta over the next 30 minutes:
    carry(K) = 0.5 * gamma * v * 30 - |theta per min| * 30 + vega * sigma * drift30
greeks on each contract's REAL IV at the last completed minute end (<= i); v = the realised per-minute variance of the
forward over the last 30 minutes; drift30 = the IV clock's expected change of ln ATM IV over the next 30 minutes
(the FOUND-frozen curve for that dte and minute, plus the found mean-reversion of today's residual against it).
In practice: an at-the-money strike when the clock expects IV to hold or rise, 150-300 points in the money when it
expects a fall (open, last hour, IV rich against its same-minute norm). Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import arena, wrap
_CH = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")
signals = wrap.with_dt(_CH, H=30, rule="cpd", days=("normal",))
