# Segmented GPU Cycles OptiX 1080x1920 @ 30 fps Render (3 clean segments of 124 frames = 372 frames total)
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$script  = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip\animate_speed_robot.py"
$fdir    = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip\frames"
New-Item -ItemType Directory -Force -Path $fdir | Out-Null

$segments = @(
    @{ s=1;   e=124 },
    @{ s=125; e=248 },
    @{ s=249; e=372 }
)

$t0 = Get-Date
foreach ($seg in $segments) {
    $st = $seg.s; $en = $seg.e
    Write-Host "=== Rendering Segment $st .. $en ==="
    & $blender --background --python $script -- --mode render --start $st --end $en
    if ($LASTEXITCODE -ne 0) { Write-Error "Segment $st..$en failed!"; exit 1 }
}

$count = (Get-ChildItem $fdir -Filter "frame_*.png").Count
$elapsed = ((Get-Date) - $t0).TotalMinutes
Write-Host ("=== DONE! Rendered {0}/372 frames in {1:N1} min ===" -f $count, $elapsed)
if ($count -lt 372) { Write-Error "Missing frames! Only $count/372 present."; exit 1 }
