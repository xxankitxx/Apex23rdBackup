from lib import *
import importlib.util
sp=importlib.util.spec_from_file_location("b2",HERE+"/"+sys.argv[1]); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
thin({"apex_edge","spot_orb45","c20_9y","t28_tt8","spot_pb45"}); show([(f"{i} {x['name']}",x["make"]) for i,x in enumerate(m.M)])
