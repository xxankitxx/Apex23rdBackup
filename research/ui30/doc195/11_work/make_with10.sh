#!/bin/bash
# The present file + agent 10's corrected repair + my cards + my switch, to see that they live together.
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1; rm -rf fix/with10; mkdir -p fix/with10/apex/static; cp orig/insight-levels.js orig/insight-model.js fix/with10/apex/static/; cd fix/with10
for p in ../../../10_work/1_tests_right.patch ../../11_zones_added.patch ../../11_zones_switch.patch; do echo "$(basename $p)"; patch -p1 --binary < $p | grep -v "^patching" ; done
mv apex/static/*.js .; rm -rf apex; node --check insight-levels.js && node --check insight-model.js && echo "syntax ok"; ls
