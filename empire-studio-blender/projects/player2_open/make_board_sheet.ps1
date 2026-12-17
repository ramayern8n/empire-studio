Add-Type -AssemblyName System.Drawing
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\board"
$files = Get-ChildItem $dir -Filter "b_*.png" | Sort-Object Name
if ($files.Count -eq 0) { throw "No board PNGs found in $dir" }

$cols = 4
$rows = [Math]::Ceiling($files.Count / $cols)
$tw = 640
$th = 360
$pad = 12
$w = $cols * $tw + ($cols + 1) * $pad
$h = $rows * $th + ($rows + 1) * $pad

$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(255, 14, 16, 24))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$bgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185, 8, 12, 22))
$fgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 56, 212, 255))

for ($i = 0; $i -lt $files.Count; $i++) {
    $c = $i % $cols
    $r = [Math]::Floor($i / $cols)
    $x = $pad + $c * ($tw + $pad)
    $y = $pad + $r * ($th + $pad)
    $im = [System.Drawing.Image]::FromFile($files[$i].FullName)
    $g.DrawImage($im, $x, $y, $tw, $th)
    $im.Dispose()
    $g.FillRectangle($bgLbl, $x + 6, $y + 6, 175, 28)
    $g.DrawString($files[$i].BaseName, $font, $fgLbl, $x + 12, $y + 8)
}

$out = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\look_board_sheet.png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$font.Dispose(); $bgLbl.Dispose(); $fgLbl.Dispose(); $g.Dispose(); $bmp.Dispose()
Write-Output "SHEET OK: $out ($($files.Count) frames)"
