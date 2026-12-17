# Bulletproof resumable 1080x1920 Cycles OptiX render (auto-retries transient GPU contention & skips done frames) + final assembly!
$ErrorActionPreference = "Continue"
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$pyBlender = "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
$proj = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_door_slam"
$script = "$proj\animate_door_slam.py"
$framesDir = "$proj\frames"
New-Item -ItemType Directory -Force -Path $framesDir | Out-Null

$segs = @(
    @{ s = 1;   e = 135 },
    @{ s = 136; e = 195 },
    @{ s = 196; e = 255 },
    @{ s = 256; e = 315 },
    @{ s = 316; e = 378 }
)

$t0 = Get-Date
foreach ($seg in $segs) {
    $ok = $false
    for ($try = 1; $try -le 4; $try++) {
        $ts = Get-Date
        Write-Host "=== Rendering segment $($seg.s)..$($seg.e) (attempt $try) ==="
        & $blender --background --python $script -- --mode render --start $seg.s --end $seg.e
        if ($LASTEXITCODE -eq 0) {
            $el = ((Get-Date) - $ts).TotalSeconds
            Write-Host "=== Segment $($seg.s)..$($seg.e) finished in $([math]::Round($el,1)) s ==="
            $ok = $true
            break
        }
        Write-Warning "Segment $($seg.s)..$($seg.e) exited $LASTEXITCODE (likely concurrent GPU contention); waiting 8s and resuming..."
        Start-Sleep -Seconds 8
    }
    if (-not $ok) {
        Write-Error "Segment $($seg.s)..$($seg.e) failed after 4 attempts!"
        exit 1
    }
}

$total = ((Get-Date) - $t0).TotalMinutes
$count = (Get-ChildItem "$framesDir\f_*.png").Count
Write-Host "ALL FRAMES RENDERED! $count / 378 frames in $([math]::Round($total,2)) minutes."

Write-Host "=== Assembling final MP4 & QA Contact Sheet ==="
& $pyBlender "$proj\assemble_short.py"
if ($LASTEXITCODE -ne 0) { Write-Error "assemble_short.py failed!"; exit 1 }
Write-Host "=== PIPELINE COMPLETE! ==="
