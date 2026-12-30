import mech, lab, sys
n=int(sys.argv[1]); lab.ev([(m["name"],m["make"]) for m in mech.MECHS[n::2]])
