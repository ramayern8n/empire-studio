$ErrorActionPreference = "Stop"
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$p = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon"

foreach ($seg in @("room", "stadium", "space")) {
    Write-Host "=== Rendering 1080x1920 Cycles OptiX segment: $seg ==="
    & $bl --background --python "$p\animate_speed_balloon.py" -- --mode render --seg $seg --samples 26
    if ($LASTEXITCODE -ne 0) { throw "Render failed on segment $seg" }
}
Write-Host "=== ALL 378 FRAMES RENDERED OK ==="
