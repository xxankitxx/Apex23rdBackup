powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | ? {\$_.CommandLine -match 'port 8801'} | % {Stop-Process -Id \$_.ProcessId}"
cd D:/ApexOptions/research/ui30/rig; (node server.mjs --port 8801 --minutes 90 > ../agents/01_work/server.log 2>&1 &) ; sleep 2
