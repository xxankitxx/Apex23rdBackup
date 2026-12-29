# Run from Windows PowerShell with argument pointing to a fresh JSON result.
param([Parameter(Mandatory=$true)] [string]$Out)
$ErrorActionPreference='Stop'
$period=Get-Date '2026-12-22 00:00:00'
$end=Get-Date '2026-12-30 00:00:00'
$profile=powercfg /qh SCHEME_CURRENT SUB_PROCESSOR
$settings=foreach ($line in $profile){
    if($line -match 'GUID Alias: (.*)'){$alias=$Matches[1].Trim()}
    if($line -match 'Current AC Power Setting Index: (.*)'){$ac=[int]$Matches[1]}
    if($line -match 'Current DC Power Setting Index: (.*)' -and $alias -match '^(PROCTHROTTLEMAX|PROCTHROTTLEMIN|PERFBOOSTMODE|PERFEPP|PROCFREQMAX|SCHEDPOLICY|SHORTSCHEDPOLICY|SYSCOOLPOL|PERFAUTONOMOUS)[12]?$'){
        [pscustomobject]@{setting=$alias;AC=$ac;DC=[int]($line.Split(':')[-1].Trim())}
    }
}
$e=Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power','Microsoft-Windows-Kernel-Processor-Power';StartTime=$period;EndTime=$end}
$transitions=$e|Where-Object { $_.Id -eq 105 -and $_.ProviderName -eq 'Microsoft-Windows-Kernel-Power' -and $_.TimeCreated.Day -in 23,24,28,29 -and $_.TimeCreated.TimeOfDay.TotalMinutes -ge 555 -and $_.TimeCreated.TimeOfDay.TotalMinutes -lt 930 }|Sort-Object TimeCreated|Select-Object @{n='local';e={$_.TimeCreated.ToString('o')}},@{n='AC';e={$_.Properties[0].Value}}
$dtt=Get-WinEvent -FilterHashtable @{LogName='Application';ProviderName='DTT','IPF';StartTime=$period;EndTime=$end}
$services=Get-CimInstance Win32_Service|Where-Object {$_.DisplayName -match '^Intel.+(Dynamic Tuning Technology|Innovation Platform Framework)'} |Select-Object DisplayName,State,StartMode
$os=Get-CimInstance Win32_OperatingSystem|Select-Object Caption,Version
[ordered]@{
    sampled=(Get-Date).ToString('o')
    os=$os
    profile=((powercfg /getactivescheme) -replace '^.*\(','') -replace '\)$',''
    processor=$settings
    services=@($services)
    logStart=$period.ToString('o')
    logEnd=$end.ToString('o')
    driverEvents=@($dtt|Group-Object ProviderName,Id,LevelDisplayName|Select-Object Name,Count)
    kernelEvents=@($e|Group-Object ProviderName,Id|Select-Object Name,Count)
    powerTransitions_0915to1530_Dec23_24_28_29=@($transitions)
}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 -LiteralPath $Out

