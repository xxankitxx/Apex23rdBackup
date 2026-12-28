# stops only this folder's runner, its server and its own Chrome (found by the runner's own profile folder)
$r = Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -match 'multi\.mjs jobs/c\d\.json' }
foreach ($p in $r) { $id = $p.ProcessId
  Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match "break.K1.work.chrome_$id(\D|$)" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
  Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.ParentProcessId -eq $id -and $_.CommandLine -match 'break.K1.simserver' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
  Stop-Process -Id $id -Force -ErrorAction SilentlyContinue; "stopped $id" }
Start-Sleep 1
Get-CimInstance Win32_Process | Where-Object { $_.Name -in 'node.exe','chrome.exe' -and $_.CommandLine -match 'break.K1' } | Select-Object ProcessId, Name | Format-Table -AutoSize
"left: " + @(Get-CimInstance Win32_Process | Where-Object { $_.Name -in 'node.exe','chrome.exe' -and $_.CommandLine -match 'break.K1' }).Count
