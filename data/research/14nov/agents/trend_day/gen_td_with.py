"""trend_day, the theme's original hypothesis (for the record): buy pullbacks WITH a detected trend day."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\trend_day")
import gen_trend_day as G


def signals(ctx):
    return G.signals(ctx, dict(mode="with"))
