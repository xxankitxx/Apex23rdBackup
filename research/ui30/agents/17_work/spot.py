"""1 Hz Nifty spot + futures of a day from the recorded ticks -> spot_<day>.json (light: spot packets only are applied)."""
import gzip,json,os,sys
D=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,"..","..","..",".."); sys.path.insert(0,R)
import tempfile; os.environ["APEX_DATA"]=tempfile.mkdtemp(prefix="a17_"); os.environ["APEX_PORT"]="8817"
from apex import feed_core
from apex.table import Table
tab=Table(create=True,name=f"a17_s_{os.getpid()}"); out=[]; bt=None; sid=None; last=0
try:
  for p in (f"{R}/data/ticks/{D}.jsonl.gz",f"{R}/data/ticks/{D}.p2.jsonl.gz"):
    if not os.path.exists(p): continue
    try:
      for line in gzip.open(p,"rt",encoding="utf-8"):
        k=line[6]
        if k=="p" and bt:
            j=line.index('"t":')+4; rt=int(line[j:line.index(",",j)])
            feed_core.apply_packet(tab,bt,json.loads(line)["d"],rt)
            s=rt//10**9
            if s!=last:
                last=s; sn=tab.snapshot(); out.append([s,float(sn["ltp"][sid]),(rt-int(sn["recv_ns"][sid]))/1e9])
        elif line.startswith('{"k":"reg"'):
            it=json.loads(line)["d"]; bt=feed_core.Registry.tokens_from_items(it); sid=[i["id"] for i in it if i["kind"]=="spot" and i["sym"]=="NIFTY"][0]
    except EOFError: pass
finally:
  json.dump(out,open(f"{H}/spot_{D}.json","w")); print(D,len(out)); tab.close(); tab.unlink()
