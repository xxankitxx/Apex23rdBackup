cd /d/ApexOptions/research/live24dec/agents/16_work
# wait for tonight's nightly job to be finished (its status file says day 24 Dec and an outcome with an end time)
for i in $(seq 1 240); do py -3.13 -B -c "import json,sys; j=json.load(open('D:/ApexOptions/data/nightly_status.json')); sys.exit(0 if j.get('day')=='2026-12-24' and str(j.get('end_t') or '')>='2026-12-24' else 1)" 2>/dev/null && break; sleep 45; done
echo nightly over $(date +%T); mkdir -p idx; cd /d/ApexOptions/data/ticks; O=/d/ApexOptions/research/live24dec/agents/16_work/idx
for p in $(ls 2026-12-24*.gz 2026-11-09*.gz 2026-11-[12]*.gz 2026-11-30*.gz 2026-12-0*.gz 2026-12-1*.gz 2026-12-2[123]*.gz); do f=${p%.jsonl.gz}
 [ $(stat -c %s $p) -gt 100000 ] || continue; [ -e $O/$f.csv ] && continue
 nice -n 15 zcat $p 2>/dev/null | nice -n 15 grep -F -e '["4.1!NIFTY BANK"' -e '["4.1!NIFTY 50"' | nice -n 15 awk '{match($0,/"t":[0-9]+/); t=substr($0,RSTART+4,10); i=index($0,"NIFTY BANK")?"B":"N"; if(t!=p[i]){split($0,a,"\\[\""); split(a[2],b,","); print i","t","b[2]","b[3]; p[i]=t}}' > $O/$f.tmp && mv $O/$f.tmp $O/$f.csv
 echo $f $(wc -l < $O/$f.csv) $(date +%T)
done; echo ALLDONE
