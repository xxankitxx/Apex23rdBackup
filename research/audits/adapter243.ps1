# Foreground, read-only. Use Windows PowerShell 5.1 for the inbox WinRT battery API.
$ErrorActionPreference = 'Stop'
$now = Get-Date
$from = [datetime]'2026-12-23T00:00:00'
$to = [datetime]'2026-12-30T00:00:00'
$battery = [Windows.Devices.Power.Battery,Windows.Devices.Power,ContentType=WindowsRuntime]::AggregateBattery.GetReport()
$status = Get-CimInstance -Namespace root/WMI -ClassName BatteryStatus | Select-Object -First 1
$budget = Get-CimInstance -Namespace root/cimv2/power -ClassName Win32_PowerMeter |
    Select-Object CurrentReading,BaseUnits,UnitModifier,SupportCapabilities,ConfiguredBudget,BudgetEnabled,MaxOperatingBudget,MinOperatingBudget
$events = @(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power';ID=105;StartTime=$from;EndTime=$to} |
    Sort-Object TimeCreated | ForEach-Object {
        $fields=@{}
        foreach ($field in ([xml]$_.ToXml()).Event.EventData.Data) { $fields[$field.Name]=$field.'#text' }
        [pscustomobject]@{local=$_.TimeCreated.ToString('o');online=[bool]::Parse($fields['AcOnline']);capacity=[long]$fields['RemainingCapacity'];full=[long]$fields['FullChargeCapacity']}
    })
$offline = @()
$lastOff = $null
foreach ($ev in $events) {
    if (!$ev.online) { $lastOff = $ev; continue }
    if ($null -ne $lastOff) {
        $duration = [math]::Round(([DateTimeOffset]::Parse($ev.local) - [DateTimeOffset]::Parse($lastOff.local)).TotalSeconds,3)
        $offline += [pscustomobject]@{off=$lastOff.local;on=$ev.local;seconds=$duration}
        $lastOff = $null
    }
}
[pscustomobject]@{
  captured=$now.ToString('o')
  online=$status.PowerOnline
  charging=$status.Charging
  discharging=$status.Discharging
  batteryStatus=$battery.Status.ToString()
  chargeRateMw=$battery.ChargeRateInMilliwatts
  designMwh=$battery.DesignCapacityInMilliwattHours
  fullMwh=$battery.FullChargeCapacityInMilliwattHours
  remainingMwh=$battery.RemainingCapacityInMilliwattHours
  fullOfDesignPct=[math]::Round(100*$battery.FullChargeCapacityInMilliwattHours/$battery.DesignCapacityInMilliwattHours,2)
  powerMeter=$budget
  queryFrom=$from.ToString('s')
  queryTo=$to.ToString('s')
  sourceChanges=$events
  matchedDcPeriods=$offline
} | ConvertTo-Json -Depth 5
