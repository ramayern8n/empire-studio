Add-Type -AssemblyName System.Drawing
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\frames"
$pick = @(24, 100, 180, 260, 315, 395, 510, 680, 830, 910, 1010, 1130)

$cols = 4; $rows = 3; $tw = 640; $th = 360; $pad = 12
$w = $cols * $tw + ($cols + 1) * $pad
$h = $rows * $th + ($rows + 1) * $pad
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(255, 14, 16, 24))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$bgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(190, 8, 12, 22))
$fgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 56, 212, 255))

for ($i = 0; $i -lt $pick.Count; $i++) {
    $fr = $pick[$i]
    $fp = Join-Path $dir ("frame_{0:D4}.png" -f $fr)
    if (-not (Test-Path $fp)) { continue }
    $c = $i % $cols; $r = [Math]::Floor($i / $cols)
    $x = $pad + $c * ($tw + $pad); $y = $pad + $r * ($th + $pad)
    $im = [System.Drawing.Image]::FromFile($fp)
    $g.DrawImage($im, $x, $y, $tw, $th)
    $im.Dispose()
    $sec = [Math]::Round($fr / 30.0, 1)
    $g.FillRectangle($bgLbl, $x + 6, $y + 6, 195, 28)
    $g.DrawString("f$fr ($($sec)s)", $font, $fgLbl, $x + 12, $y + 8)
}

$out = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\final_qc_sheet.png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$font.Dispose(); $bgLbl.Dispose(); $fgLbl.Dispose(); $g.Dispose(); $bmp.Dispose()
Write-Output "FINAL QC SHEET OK: $out"
