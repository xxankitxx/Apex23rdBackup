# Builds the two patches from orig/ and the changed copies, then checks them against the live files (check only, nothing is applied).
#   1_levels.patch   the class, one write a step, what became of each break, tests/test_strike_levels_195.py
#   2_restart.patch  on top of it: a restart inside the day keeps the levels, and its test
set -e
W="D:/ApexOptions/research/ui30/doc195/07_work"; cd "$W"; rm -rf pb; mkdir -p pb/a/apex/engine pb/b/apex/engine pb/a/tests pb/b/tests
mk() { (cd pb && git -c core.autocrlf=false -c core.safecrlf=false diff --no-index --no-prefix --no-color a b > "../$1" || true); }
T=test_strike_levels_195.py; N=$(grep -n "^def test_the_engine_keeps_the_levels_over_a_restart" $T | cut -d: -f1)
cp orig/strike_levels.py pb/a/apex/engine/; cp new/strike_levels.py pb/b/apex/engine/; cp orig/engine_main.py pb/a/apex/; cp new/engine_main.py pb/b/apex/
head -n $((N-3)) $T > pb/b/tests/$T; mk 1_levels.patch
cp new/strike_levels.py pb/a/apex/engine/; cp new/engine_main.py pb/a/apex/; cp new_restart/engine_main.py pb/b/apex/; cp pb/b/tests/$T pb/a/tests/$T; cp $T pb/b/tests/$T; mk 2_restart.patch
rm -rf pb; wc -l 1_levels.patch 2_restart.patch
# proof: applied one after the other to fresh copies of the LIVE files in a throw-away folder, the result must equal the tested copies
S="$(mktemp -d)"; mkdir -p "$S/apex/engine" "$S/tests"; cp /d/ApexOptions/apex/engine/strike_levels.py "$S/apex/engine/"; cp /d/ApexOptions/apex/engine_main.py "$S/apex/"
cd "$S"; git apply -p1 "$W/1_levels.patch"; cmp apex/engine/strike_levels.py "$W/new/strike_levels.py" && cmp apex/engine_main.py "$W/new/engine_main.py" && py -3.13 -c "compile(open('tests/$T',encoding='utf-8').read(),'t','exec')" && echo "patch 1 on the live files = the tested copies, $(grep -c '^def test_' tests/$T) tests"
git apply -p1 "$W/2_restart.patch"; cmp apex/engine_main.py "$W/new_restart/engine_main.py" && cmp <(tr -d "\r" < tests/$T) <(tr -d "\r" < "$W/$T") &&   # git writes a new file with Windows line ends here
  echo "patch 2 on top of it = the tested copy, $(grep -c '^def test_' tests/$T) tests"
cd "$W"; rm -rf "$S"
cd /d/ApexOptions && git apply --check "$W/1_levels.patch" && echo "git apply --check on the live tree: fine"
