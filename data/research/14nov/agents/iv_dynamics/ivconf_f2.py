"""Finalist 2 (iv_dynamics): the same IV-confirmed continuation, afternoon only (12:15-14:45), normal days."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import ivconf
signals = ivconf.make(ZT=0.40, A=0.10, COOL=30, days=("normal",), first_min=180, fallback=True)
