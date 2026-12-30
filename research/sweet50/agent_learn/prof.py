import sys,cProfile,pstats,time; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_learn']
import bench as B
t=time.time(); B.load(); print("load",time.time()-t); t=time.time(); B.run(B.pair); print("pair",time.time()-t)
Ms={m["name"]:m["make"] for m in B.mechs(B.HERE+"agent_learn/"+sys.argv[1])}
pr=cProfile.Profile(); pr.enable(); B.run(Ms[sys.argv[2]]); pr.disable(); pstats.Stats(pr).sort_stats("tottime").print_stats(14)
