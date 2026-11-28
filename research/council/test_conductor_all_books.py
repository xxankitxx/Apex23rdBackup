"""
Test multi-book Conductor pool interactions on normal days.
Compares:
1. adv_expand alone (our calibrated production model)
2. t28_fwd alone
3. t28_fill alone
4. adv_expand + t28_fill
5. adv_expand + t28_fwd
6. adv_expand + t28_fwd + t28_fill (full trio)
"""
import pandas as pd
from apex import fastlab as FL

# Let's check how Conductor prioritizes them
from apex.engine import conductor as cond

print("Conductor books analysis script ready.")
