"""Runs a script and says how long it took by the wall clock and in processor time."""
import sys,time,runpy; a,b=time.time(),time.process_time(); sys.argv=sys.argv[1:]
try: runpy.run_path(sys.argv[0],run_name='__main__')
finally: print('[wall',round(time.time()-a),'s, processor',round(time.process_time()-b),'s]')
