# paper_burger: resumable 1080x1920 Cycles OptiX render in 3 segments + assembly.
# DO NOT RUN while other renders use the GPU. The script itself refuses to start if the GPU is busy (>35% for 3 checks).
$ErrorActionPreference = "Continue"
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$proj = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\paper_burger"
$script = "$proj\animate_burger.py"
New-Item -ItemType Directory -Force -Path "$proj\frames" | Out-Null

$busy = 0
for ($k = 0; $k -lt 3; $k++) {
    $u = [int](& nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | Select-Object -First 1)
    if ($u -gt 35) { $busy++ }
    Start-Sleep -Seconds 4
}
if ($busy -ge 2) { Write-Error "GPU is busy with another render. Aborting so nothing is slowed down."; exit 2 }

$segs = @(@{ s = 1; e = 100 }, @{ s = 101; e = 200 }, @{ s = 201; e = 300 })
$t0 = Get-Date
foreach ($seg in $segs) {
    $ok = $false
    for ($try = 1; $try -le 4; $try++) {
        Write-Host "=== segment $($seg.s)..$($seg.e) attempt $try ==="
        & $blender --background --python $script -- --mode render --start $seg.s --end $seg.e
        if ($LASTEXITCODE -eq 0) { $ok = $true; break }
        Start-Sleep -Seconds 8
    }
    if (-not $ok) { Write-Error "segment $($seg.s)..$($seg.e) failed"; exit 1 }
}
Write-Host "frames done in $([math]::Round(((Get-Date) - $t0).TotalMinutes, 1)) min"
& python "$proj\assemble_short.py"
