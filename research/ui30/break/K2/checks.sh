# the page checks against my repaired copy: sh checks.sh STATIC OUT
cd "D:/ApexOptions/research/ui30/break/K2/root"; rm -rf apex/static; cp -r "$1" apex/static; : > "$2"; ok=0; bad=""
for t in tests/*.cjs; do b=$(basename $t .cjs); case $b in live187_flicker_measure|live_card_25dec_states) continue;; esac
 if timeout 100 node $t > ../logs/chk_$b.log 2>&1; then ok=$((ok+1)); else bad="$bad $b"; fi; done
echo "passed $ok; failed:$bad" > "$2"
