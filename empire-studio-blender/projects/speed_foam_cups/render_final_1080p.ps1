# Render `speed_foam_cups` 378 frames (1080x1920 @ 30fps, Cycles OptiX) in 3 clean segments!
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$script  = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\animate_foam_cups.py"
$segments = @(
    @{ S = 1;   E = 126 },
    @{ S = 127; E = 252 },
    @{ S = 253; E = 378 }
)
foreach ($seg in $segments) {
    Write-Output "=== Rendering frames $($seg.S)..$($seg.E) ==="
    & $blender --background --python $script -- --mode render --start $seg.S --end $seg.E
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Blender failed on frames $($seg.S)..$($seg.E)"
        exit $LASTEXITCODE
    }
}
Write-Output "=== ALL 378 FRAMES RENDERED ==="
