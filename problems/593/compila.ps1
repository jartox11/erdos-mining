# Compila en este portátil a prioridad baja. Se puede cortar y relanzar: lake sigue por donde iba.
(Get-Process -Id $PID).PriorityClass = 'Idle'
$env:PATH = "$HOME\.elan\bin;$env:PATH"
Set-Location "$PSScriptRoot\ws"
"INICIO $(Get-Date -Format s)" | Tee-Object ..\mathlib.log
lake exe cache get 2>&1 | Tee-Object ..\mathlib.log -Append
if ($LASTEXITCODE) { "FALLO de la caché: $LASTEXITCODE"; exit 1 }
"INICIO $(Get-Date -Format s)" | Set-Content ..\compila.log
lake build Erdos593 Erdos593.FCAdapter 2>&1 | Tee-Object ..\compila.log -Append | Select-Object -Last 15
"FIN $LASTEXITCODE $(Get-Date -Format s)" | Tee-Object ..\compila.log -Append
