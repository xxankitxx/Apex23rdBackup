# my card test alone on a small throwaway copy:  bash card_only.sh after
cd "$(dirname "$0")"; W=${1:-after}; R=../../../..; M=mirror_card; rm -rf $M; mkdir -p $M/apex/static $M/tests; cp $R/apex/static/*.js $R/apex/static/*.html $R/apex/static/*.css $M/apex/static/; cp $R/tests/*.cjs $R/tests/*.js $M/tests/; cp -r $R/tests/fixtures $R/tests/js $M/tests/ 2>/dev/null
mkdir -p $M/research/ui30/build; cp $R/research/ui30/build/view_example.json $R/research/ui30/build/trade_example.json $M/research/ui30/build/
cp $W/apex/static/*.js $M/apex/static/; cp tests/*.cjs $M/tests/; (cd $M; timeout 50 node tests/held_card_195.cjs); rm -rf $M
