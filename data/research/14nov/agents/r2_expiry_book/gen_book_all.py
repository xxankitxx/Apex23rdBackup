"""F3 (r2_expiry_book): the control for F2: the same three-stream expiry book with the busy-follow leg on BOTH sides.
F2 minus F3 out of sample is the test of the PE-over-CE asymmetry. Found: +313 alone, 4.3 trades a day; pooled +320
(null +137)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as L
q = dict(q=0.10)
signals = L.book([(L.gk(0.80), q), (L.fb(), q), (L.hmm(10, 0.2, 0.7), q)])
