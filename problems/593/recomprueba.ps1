# Vuelve a validar los 173 módulos con el núcleo de Lean, en tandas de 6 y a prioridad baja. Mathlib se da por bueno.
# Reanudable: lo ya validado queda en replay*.tmp.
(Get-Process -Id $PID).PriorityClass = 'Idle'
$env:PATH = "$HOME\.elan\bin;$env:PATH"
Set-Location "$PSScriptRoot\ws"
$mods = (Get-Content ..\compila.json -Raw | ConvertFrom-Json).modulos.PSObject.Properties.Name | Sort-Object
$hechos = @(Get-Content ..\replay*.tmp -EA 0 | Where-Object { $_ -match '^ok ' } | ForEach-Object { $_.Substring(3) })
$falta = @($mods | Where-Object { $_ -notin $hechos })
$lotes = for ($i = 0; $i -lt $falta.Count; $i += 6) { , @($falta[$i..([math]::Min($i + 5, $falta.Count - 1))]) }
$lotes | ForEach-Object -ThrottleLimit 5 -Parallel {
  while ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB -lt 15) { Start-Sleep 5 }
  $mio = $_; lake env lean --run ..\evidence\Replay593.lean @mio 2>&1 | ForEach-Object { Add-Content "..\replay-$($mio[0]).tmp" "$_" }
}
$res = Get-Content ..\replay*.tmp | Sort-Object -Unique
$res | Set-Content ..\evidence\replay.log
"FIN {0} de {1} bien" -f @($res | Where-Object { $_ -match '^ok ' }).Count, $mods.Count | Tee-Object ..\evidence\replay.log -Append
