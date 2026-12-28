#!/bin/sh
# mkpatch.sh NAME REPO_PATH : line patch from NAME.orig to new/NAME, written as a/REPO_PATH b/REPO_PATH
n=$1; p=$2
diff -u --label "a/$p" --label "b/$p" "$n.orig" "new/$n" > "$n.patch"
echo "$n.patch: $(grep -c '^+[^+]' $n.patch) lines added, $(grep -c '^-[^-]' $n.patch) removed"
( cd "D:/ApexOptions" && git apply --check "research/ui30/doc195/21_work/patch/$n.patch" && echo "applies to the file as it stands now (checked only, nothing written)" )
