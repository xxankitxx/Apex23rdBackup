bash D:/ApexOptions/research/ui30/agents/01_work/restart.sh
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | ? {\$_.CommandLine -match 'port 8801'} | % {Stop-Process -Id \$_.ProcessId}"
cd D:/ApexOptions/research/ui30/rig; (node server.mjs --port 8801 --static ../build/static_before --minutes 40 > ../agents/01_work/server2.log 2>&1 &) ; sleep 2
bash ../agents/01_work/matrix.sh clock6:12 observer_off:12 no_files:12 closed:9 flat:9 old_book:9 held_lose:9 sale:54 > ../agents/01_work/matrix2.txt 2>&1
