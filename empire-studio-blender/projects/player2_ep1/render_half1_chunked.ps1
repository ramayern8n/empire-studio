param(
    [string]$Only = "all",
    [int]$Samples = 20,
    [int]$ChunkSize = 500
)

$ErrorActionPreference = "Stop"
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$py = "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1"

$jobs = @(
    @{ Id = "open"; Script = "ep1_open_v3_cinema25.py"; Total = 1200; MuxTag = "00_open_v3"; FramesDir = "open_v3_frames" },
    @{ Id = "b1";   Script = "ep1_block01_rope_boy.py"; Total = 2547; MuxTag = "01_block1";  FramesDir = "b1_frames" },
    @{ Id = "b2";   Script = "ep1_block02_the_exploit.py"; Total = 2869; MuxTag = "02_block2"; FramesDir = "b2_frames" },
    @{ Id = "b3";   Script = "ep1_block03_thirty_three.py"; Total = 1559; MuxTag = "03_block3"; FramesDir = "b3_frames" },
    @{ Id = "b4";   Script = "ep1_block04_fine_print.py"; Total = 1727; MuxTag = "04_block4"; FramesDir = "b4_frames" }
)

foreach ($j in $jobs) {
    if ($Only -ne "all" -and $Only -ne $j.Id) { continue }
    $fdir = Join-Path $dir $j.FramesDir
    if (-not (Test-Path $fdir)) { New-Item -ItemType Directory -Path $fdir | Out-Null }

    Write-Host "`n================ RENDER $($j.Id.ToUpper()) (1..$($j.Total), EEVEE $Samples spp) ================"
    for ($s = 1; $s -le $j.Total; $s += $ChunkSize) {
        $e = [math]::Min($j.Total, $s + $ChunkSize - 1)
        # Skip chunk completely if all frames in [s..e] already exist!
        $missing = 0
        for ($fr = $s; $fr -le $e; $fr++) {
            $fp = Join-Path $fdir ("frame_{0:D4}.png" -f $fr)
            if (-not (Test-Path $fp) -or (Get-Item $fp).Length -le 10000) {
                $missing++
                break
            }
        }
        if ($missing -eq 0) {
            Write-Host "[$($j.Id)] chunk $s..$e already complete - skipping."
            continue
        }
        $t0 = Get-Date
        Write-Host "[$($j.Id)] rendering chunk $s..$e ..."
        & $bl --background --python (Join-Path $dir $j.Script) -- --mode render --engine EEVEE --samples $Samples --start $s --end $e
        if ($LASTEXITCODE -ne 0) {
            throw "Blender failed on $($j.Id) chunk $s..$e (exit $LASTEXITCODE)"
        }
        $dt = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
        Write-Host "[$($j.Id)] chunk $s..$e finished in ${dt}s"
    }

    Write-Host "[$($j.Id)] muxing segment $($j.MuxTag)..."
    & $py (Join-Path $dir "assemble_half1.py") --mux-one $j.MuxTag
    if ($LASTEXITCODE -ne 0) {
        throw "Mux failed on $($j.Id)"
    }
}

if ($Only -eq "all") {
    Write-Host "`n================ ASSEMBLING HALF 1 MASTER & QC ================"
    & $py (Join-Path $dir "assemble_half1.py")
    if ($LASTEXITCODE -ne 0) { throw "Master assembly failed" }
    # Stitch 20-frame final QC sheet
    Add-Type -AssemblyName System.Drawing
    $qcDir = Join-Path $dir "half1_qc_frames"
    $imgs = Get-ChildItem $qcDir -Filter "*.png" | Sort-Object Name
    $cols = 5; $rows = [math]::Ceiling($imgs.Count / $cols); $cw = 640; $ch = 360
    $bmp = New-Object System.Drawing.Bitmap ($cols*$cw), ($rows*$ch)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb(14,16,22))
    $font = New-Object System.Drawing.Font("Segoe UI", 16, [System.Drawing.FontStyle]::Bold)
    $bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185,10,12,18))
    for ($i = 0; $i -lt $imgs.Count; $i++) {
        $im = [System.Drawing.Image]::FromFile($imgs[$i].FullName)
        $x = ($i % $cols)*$cw; $y = [math]::Floor($i/$cols)*$ch
        $g.DrawImage($im, $x, $y, $cw, $ch)
        $g.FillRectangle($bg, $x+8, $y+8, 130, 30)
        $g.DrawString($imgs[$i].BaseName, $font, [System.Drawing.Brushes]::White, $x+14, $y+11)
        $im.Dispose()
    }
    $out = Join-Path $dir "half1_final_qc_sheet.png"
    $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "[HALF1_ALL_COMPLETE] Master + QC Sheet saved -> $out"
}
