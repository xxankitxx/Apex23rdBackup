import os,csv,gzip,sys
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30));hms=lambda t:datetime.fromtimestamp(t,IST).strftime("%H:%M:%S.%f")[:-4]
a,b=sys.argv[2:4]
for r in csv.DictReader(gzip.open(f"ex_{sys.argv[1]}.csv.gz","rt")):
    t=hms(float(r["at"]))
    if a<=t<b: print(t,"held" if r["held"]=="1" else "flat","PAUSED" if r["halted"]=="1" else "", "q",r["q"][:6],"fut",r["fut"],"watch",r["watch_s"],"gaps",r["gaps"],"cand",r["candidates"],"sup",r["sup_level"],r["sup_strength"],"res",r["res_level"],r["res_strength"],"room",r["room_level"],r["room_status"],"| rec",r["rec_hard"],r["rec_soft"],r["rec_why"],"| stream",r["reconnects"],r["fgaps"],"| skipped",r["skipped"],r["gaps_seen"],r["age_rejected"],r["reordered"])
