from lib import *
def brk13(day, trig, m, t, closed, ctx):
    if m["book"] == "noise_brk" and tod(trig) < 13: return "x"
def nobrk(day, trig, m, t, closed, ctx):
    if m["book"] == "noise_brk": return "x"
def noedge1113(day, trig, m, t, closed, ctx):
    if m["book"] == "apex_edge" and 11 <= tod(trig) < 13: return "x"
def lead14(day, trig, m, t, closed, ctx):
    if fam(m["book"]) == "Leader" and tod(trig) >= 14: return "x"
def brkd1(day, trig, m, t, closed, ctx):
    if m["book"] == "noise_brk" and dte(day) == 1: return "x"
for n, r in [("brk13", brk13), ("nobrk", nobrk), ("noedge1113", noedge1113), ("lead14", lead14), ("brkd1", brkd1)]:
    show(n, extra=r)
