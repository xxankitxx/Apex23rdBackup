import gzip,json,re
# price of each live contract in the 4 s after trigger (entry & exit), from the tape: what a step delay of 1.5 s was worth
d=json.load(open("D:/ApexOptions/data/paper/2026-12-24.json"))["conductor"]["trades"]
for t in d: print(t["key"],"trig %.2f in %.2f"%(t["trigger_t"],t["t_in"]),"xtrig",t.get("exit_trigger_t"),"out %.2f"%t["t_out"],t["entry"],t["exit"],t["reason"][:30])
