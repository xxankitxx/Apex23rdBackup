for x in 11-27 11-30 12-03 12-08 12-09 12-10 12-11 12-14 12-15 12-16 12-17 12-18 12-21 12-22 12-23; do f=D:/ApexOptions/data/ticks/2026-$x.jsonl.gz
 printf '%s ' $(basename $f .jsonl.gz)
 zcat "$f" 2>/dev/null | head -n 350000 | grep -F '"4.1!NIFTY 50"' | awk '{ if (match($0,/"t":[0-9]+/)) { t=substr($0,RSTART+4,10)+substr($0,RSTART+14,9)/1e9; k=split($0,a,","); e=a[k-1]+0; s=(t+19800)%86400; if (e>1.7e9 && s>33360) {d=t-e; n++; sum+=d; if(n==1||d<m)m=d; if(n==1||d>x)x=d; if(n==1)f=s; l=s} } } END{printf "from %02d:%02d to %02d:%02d n=%d min=%.2f mean=%.2f\n",f/3600,(f%3600)/60,l/3600,(l%3600)/60,n,m,sum/n}'
done
