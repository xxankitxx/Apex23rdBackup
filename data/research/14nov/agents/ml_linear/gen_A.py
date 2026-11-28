"""ml_linear finalist A: frozen mirrored ridge per time-of-day block (all four blocks, q 0.03), see gen_ml.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_ml


def signals(ctx):
    return gen_ml.signals(ctx, os.path.join(HERE, "model_A.json"))
