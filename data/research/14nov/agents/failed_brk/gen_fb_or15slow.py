"""FINALIST 2 (failed_brk): expiry days only, the SLOW failure of the 15-minute opening range: the forward closes
outside the first 15 minutes' range, stays out >= 7 minutes, then comes back 6 pts inside within 30 minutes of the
break (poke under half a day-sigma) -> buy against the break with the champion's expiry ladder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb_books as B
signals = B.union(B.OR15_X)
