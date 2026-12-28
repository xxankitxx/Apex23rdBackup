#!/bin/sh
# runlab.sh old|new tests... : with the patched copies (new) or the project's own files (old)
w=$1; shift
export SWAP195=$w APEX_PORT=8921 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="D:/ApexOptions/research/ui30/doc195/21_work/patch;D:/ApexOptions"
cd "D:/ApexOptions/research/ui30/doc195/21_work/patch" && timeout 560 py -3.13 -u -m pytest -p swap195 -p no:cacheprovider --noconftest --rootdir . -q --tb=line "$@"
