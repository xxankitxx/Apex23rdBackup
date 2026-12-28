cd /d/ApexOptions/research/ui30/build/B6_work
for sc in flat held_win sale closed; do
  echo "== $sc $(date +%H:%M:%S)"
  timeout 500 node multi.mjs $sc r_$sc "1280x800,1366x768,1536x864,1920x1080,2560x1440" 2>&1 | grep -v "^Warning\|^finally\|\^$\|^$"
done
echo "all done $(date +%H:%M:%S)"
