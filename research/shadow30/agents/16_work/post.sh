P="nice -n 15 py -3.13 -B"
$P run_exits.py > run_exits.txt 2>&1; $P ana_exits.py > ana_exits.txt 2>&1; $P ctl_exits.py > ctl.txt 2>&1; $P days.py > days.txt 2>&1; $P agree.py > agree.txt 2>&1; $P corr.py > corr.txt 2>&1; $P two_ana.py > two_ana.txt 2>&1; echo done > ALLDONE
