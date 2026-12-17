# Espera a máquina ficar livre (RAM e VRAM) e só então renderiza as imagens-conceito. Não encerra nenhum processo de ninguém.
$blender='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$here=$PSScriptRoot
$log=Join-Path $here 'out\queue.log'; New-Item -ItemType Directory -Force (Join-Path $here 'out') | Out-Null
function Log($m){ "$(Get-Date -Format HH:mm:ss) $m" | Tee-Object -FilePath $log -Append }
Log 'aguardando RAM livre > 7 GB e VRAM em uso < 3 GB'
while($true){
  $ram=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
  $vram=[int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
  if($ram -gt 7 -and $vram -lt 3000){break}
  Start-Sleep -Seconds 60
}
Log "livre: RAM=$([math]::Round($ram,1)) GB, VRAM=$vram MB"
foreach($s in 'hall_deer','cafe_cameos','gym_cameos'){
  & $blender -b --factory-startup -P (Join-Path $here 'render_conceitos.py') -- --scene $s --w 1280 --samples 48 *> (Join-Path $here "out\$s.log")
  Log "$s exit=$LASTEXITCODE"
}
Log 'FIM'
