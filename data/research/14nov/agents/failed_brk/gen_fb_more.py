"""FINALIST 3 (failed_brk): the book plus more normal-day trades: failures (6 pts back inside within 30 min) of the
15 / 30-minute opening range and of the day's extreme decided 10:45-11:45, with the champion's normal ladder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb_books as B
signals = B.union(B.PDX_N, B.MID_N, B.PDX_X, B.OR15_X)
