#!/bin/sh
# two more windows of 24 December for my own server: before and across the open, and across 15:30 to the close
cd "D:/ApexOptions/research/ui30/break/K2" || exit 1

echo "close start $(date +%T)"; py -3.13 -B build_tape.py close 2026-12-24 15:24 15:46 && node pack.mjs close; echo "close end $(date +%T)"
