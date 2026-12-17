# Bulletproof chunked Cycles OptiX 1080p render for hippo_dentist (270 frames, 60-frame chunks + GPU-free check!)
$ErrorActionPreference = "Stop"
$proj = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\hippo_dentist"
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"

# Wait cleanly if another Blender process is currently using the RTX 4060
while ($true) {
    $busy = Get-Process blender -ErrorAction SilentlyContinue
    if (-not $busy) { break }
    Write-Host "[WAIT] Another Blender render is active (PID $($busy.Id -join ',')). Checking again in 20s..."
    Start-Sleep 20
}

$chunks = @(
    @(1, 68),
    @(69, 136),
    @(137, 204),
    @(205, 270)
)

foreach ($ch in $chunks) {
    $s = $ch[0]; $e = $ch[1]
    $ok = $false
    for ($try = 1; $try -le 3; $try++) {
        Write-Host "=== Rendering frames $s..$e (attempt $try) ==="
        & $blender --background --python "$proj\animate_hippo_dentist.py" -- --mode render --start $s --end $e
        if ($LASTEXITCODE -eq 0) { $ok = $true; break }
        Write-Host "[WARN] Chunk $s..$e exited $LASTEXITCODE; sleeping 8s before retry..."
        Start-Sleep 8
    }
    if (-not $ok) { throw "Chunk $s..$e failed after 3 attempts!" }
    Start-Sleep 3
}

Write-Host "=== Assembling final MP4 ==="
& "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "$proj\assemble_short.py"
