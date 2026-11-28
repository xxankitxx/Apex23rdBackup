"""trend_day, the trend-day half only: fade a detected trend day when the heavyweights' breadth turns against it."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\trend_day")
import gen_trend_day as G


def signals(ctx):
    return G.signals(ctx, dict(mode="div"))
