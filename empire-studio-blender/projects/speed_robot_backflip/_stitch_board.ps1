# Stitch all Look Board frames into ONE single contact sheet (`board_sheet.png`)
Add-Type -AssemblyName System.Drawing
$proj = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip"
$bdir = Join-Path $proj "board"
$files = Get-ChildItem $bdir -Filter "board_f*.png" | Sort-Object Name
if ($files.Count -eq 0) { Write-Error "No board frames found in $bdir"; exit 1 }

$cols = 7; $rows = [math]::Ceiling($files.Count / $cols)
$cw = 270; $ch = 480
$bmp = New-Object System.Drawing.Bitmap ($cols*$cw), ($rows*$ch)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.Clear([System.Drawing.Color]::FromArgb(14,16,20))
$font = New-Object System.Drawing.Font("Consolas", 14, [System.Drawing.FontStyle]::Bold)
$bgBr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(190,0,0,0))

for ($i=0; $i -lt $files.Count; $i++) {
    $img = [System.Drawing.Image]::FromFile($files[$i].FullName)
    $x = ($i % $cols) * $cw; $y = [math]::Floor($i / $cols) * $ch
    $g.DrawImage($img, $x, $y, $cw, $ch)
    $g.FillRectangle($bgBr, $x, $y, 118, 24)
    $g.DrawString($files[$i].BaseName, $font, [System.Drawing.Brushes]::Cyan, $x+6, $y+3)
    $img.Dispose()
}
$out = Join-Path $proj "board_sheet.png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose(); $font.Dispose(); $bgBr.Dispose()
Write-Host "SAVED BOARD SHEET: $out ($($files.Count) frames)"
