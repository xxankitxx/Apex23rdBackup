from lib import *
import time; m=b.mechs(HERE+"/mech.py"); thin({"apex_edge","spot_orb45","c20_9y","t28_tt8"}); t=time.time()
show([(f"{i} {x['name']}",x["make"]) for i,x in enumerate(m)]); print(time.time()-t)
