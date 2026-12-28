cd /d/ApexOptions; W=research/ui30/doc194/06_work
rm -rf $W/fix/apex/static; cp -r apex/static $W/fix/apex/static; rm -rf $W/fix/apex/static/live; cp apex/engine/dashboard_evidence.py $W/fix/apex/engine/; py -3.13 $W/patch.py || exit 1
cd $W/fix; node tests/doc194_06_sale.cjs | tail -1
for t in "$@"; do a=-; b=$(timeout 60 node tests/$t.cjs >../o.txt 2>&1; echo $?); [ $b != 0 ] && { a=$(cd ../pres; timeout 60 node tests/$t.cjs >/dev/null 2>&1; echo $?); grep -m3 -E "Error|FAIL" ../o.txt; }; echo "$t fixed=$b present=$a"; done
