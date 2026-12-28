cd "$(dirname "$0")"; : > final2.txt; say(){ echo "$(date +%H:%M:%S) $*" >> final2.txt; }
for v in fix/s1 fix/s3; do n=${v/\//_}_on; node attack.mjs $v on $n.json > $n.txt 2> $n.err; say "attack $v exit $? $(tail -1 $n.txt)"; done
LIMIT=240 bash run_tests.sh fix/s3 on ideas184_model ideas186_model live187_panel dashboard_169 exact_contract_25dec levels_oi_25dec evidence194_25dec ideas186_levels ideas182_levels ideas184_levels ideas182_avwap avwap_lights_25dec > tests_s3_on.txt 2>&1; say "tests on done"
LIMIT=240 bash run_tests.sh fix/s3 off > tests_s3_off.txt 2>&1
LIMIT=240 bash run_tests.sh fix/s3 off exact_contract_25dec dashboard_169 doc194_call_order_25dec call_ages_25dec avwap_lights_25dec ideas182_queue ideas184_stocks ideas184_pipeline peer171 observer187 observer_24dec >> tests_s3_off.txt 2>&1; say "tests off done"
for d in 23 24; do HASH=1 node days.mjs $d fix/s3 off 0 d${d}_s3_off.json > h.txt 2>&1; say "hash $d $(grep -o '"hash":"[0-9a-f]*"' h.txt)"; done; rm -f h.txt
: > final_on.txt
for d in 23 24; do for v in fix/s1 fix/s3; do node days.mjs $d $v on 0 d${d}_$(basename $v)_on.json >> final_on.txt 2>&1; done; done; say "days on done"
: > fuzz_final.txt
for s in 0 14 28; do SEED0=$s node fuzz.mjs fix/s3 on 14 >> fuzz_final.txt 2>&1; done
node fuzz.mjs fix/s3 on 6 clean >> fuzz_final.txt 2>&1; cmp clean_orig_on.txt clean_fix_s3_on.txt >> fuzz_final.txt 2>&1 && echo "clean runs identical" >> fuzz_final.txt; say finished
