"""F2 (r2_expiry_book): an ADDITIVE expiry-day book, three streams in priority order (earlier first on a tie), one
position at a time, each with the champion's expiry ladder plus the writer-flow exit for losing trades (q 0.10):
  1. greeks_select late deep-ITM momentum (gk.make mom, W 20, g 0.30, dt 0.80; pre-registered, not re-tuned)
  2. failed_brk slow failure of the 15-minute opening range (fb_books.OR15_X, unchanged)
  3. regime busy-state FOLLOW of a 10-minute 0.2-sigma stretch (P(busy) >= 0.7), PUT SIDE ONLY (the PE-over-CE
     asymmetry seen on found expiry days; the all-sides control is gen_book_all.py)
Found: +324 alone, 3.2 trades a day; pooled with the champion +302 (zero-return null of the same trades -63)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as L
q = dict(q=0.10)
signals = L.book([(L.gk(0.80), q), (L.fb(), q), (L.hmm(10, 0.2, 0.7), dict(q=0.10, sides=("PE",)))])
