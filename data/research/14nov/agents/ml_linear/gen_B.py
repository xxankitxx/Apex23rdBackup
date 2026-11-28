"""ml_linear finalist B: frozen mirrored ridge for the 10:00-11:30 block only (q 0.05), see gen_ml.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_ml


def signals(ctx):
    return gen_ml.signals(ctx, os.path.join(HERE, "model_B.json"))
