# fixed panels, only to know the ground (counted)
import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import bench as B, learn_base as M
P=B.load(); 
def fx(bk,ex="own"):
    return lambda: (lambda s: M.pick(s,bk,ex))
for n in [["apex_edge"],["spot_orb45"],["c20_9y"],["c20_9s"],["fx_c20_9y"],["c20_9t"],["c20_9v"],["pm_c20_9y"],["c20_9e"],["apex_edge","c20_9y"],["apex_edge","spot_orb45","c20_9y"],["c20_9y","apex_edge","spot_orb45"],["apex_edge","spot_orb45","fx_c20_9y"]]:
    r=B.run(fx(n)); print(B.line("+".join(n),B.stat(r)), "%.2f %.2f"%(B.stat(r,P["days"][:15])["score"],B.stat(r,P["days"][15:])["score"]))
for e in ["sell +10","sell +15","sell +20","sell +30","sell +10, stop -10","stop -10","after +10 keep +3","wait for +10, stop -30"]:
    r=B.run(fx(M.PAIR,e)); print(B.line("pair "+e,B.stat(r)), "%.2f %.2f"%(B.stat(r,P["days"][:15])["score"],B.stat(r,P["days"][15:])["score"]))
