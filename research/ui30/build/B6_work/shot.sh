# shot.sh name scenario size [extra]
cd /d/ApexOptions/research/ui30/rig; n=$1; sc=$2; sz=$3; shift 3
node shot.mjs --url "http://127.0.0.1:8846/?scenario=$sc" --size $sz --work ../build/B6_work --out ../build/B6_work/$n "$@" 2>&1
