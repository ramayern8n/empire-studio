# Bulletproof chunked 1080x1920 Cycles OptiX render for `speed_foam_cups` (skips already-rendered frames & retries once on GPU spike!)
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$script  = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\animate_foam_cups.py"
$framesDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\frames"
$segments = @(
    @{ S = 1;   E = 126 },
    @{ S = 127; E = 190 },
    @{ S = 191; E = 254 },
    @{ S = 255; E = 316 },
    @{ S = 317; E = 378 }
)
foreach ($seg in $segments) {
    $attempt = 0
    while ($attempt -lt 3) {
        $attempt++
        $missing = 0
        for ($f = $seg.S; $f -le $seg.E; $f++) {
            $p = Join-Path $framesDir ("frame_{0:D4}.png" -f $f)
            if (!(Test-Path $p) -or ((Get-Item $p).Length -le 50000)) { $missing++ }
        }
        if ($missing -eq 0) {
            Write-Output "=== Segment $($seg.S)..$($seg.E) already complete ==="
            break
        }
        Write-Output "=== Rendering frames $($seg.S)..$($seg.E) (missing=$missing, attempt=$attempt) ==="
        & $blender --background --python $script -- --mode render --start $seg.S --end $seg.E
        if ($LASTEXITCODE -eq 0) { break }
        Write-Output "Segment $($seg.S)..$($seg.E) exited $LASTEXITCODE — waiting 8s before retry..."
        Start-Sleep -Seconds 8
    }
}
Write-Output "=== RENDER PASS FINISHED ==="
