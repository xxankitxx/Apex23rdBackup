O=../build/B5_work
for z in 1280x720 2560x1440; do node shot.mjs --url "http://127.0.0.1:8845/?scenario=held_win" --size $z --wait 6 --full --eval "$(cat $O/audit.js)" --out $O/a_$z > $O/a_$z.log 2>&1; done
P="#lights,#oneRemark,#cmt,#voicecard,#tcard,#agree,#heldcard,#swatch,#phold,#indc,#indb,#mmap,#shadow"
for sc in gap20 sale; do node shot.mjs --url "http://127.0.0.1:8845/?scenario=$sc" --size 1366x768 --wait 4 --full --watch 50 --watch-out $O/w_$sc.json --panels "$P" --shots 30,48 --text "#lights,#oneRemark" --out $O/w_$sc > $O/w_$sc.log 2>&1; done; echo finished
