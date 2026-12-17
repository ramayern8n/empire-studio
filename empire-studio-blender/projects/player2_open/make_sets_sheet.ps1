Add-Type -AssemblyName System.Drawing
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\renders\player2_preview"
$names = @(
    "set_01_hallway.png",
    "set_01b_cafeteria.png",
    "set_02_courtyard.png",
    "set_03_nana_kitchen.png",
    "set_04_kyle_mansion.png",
    "set_05_boss_trial.png"
)
$labels = @(
    "1. School Hallway & Trophy Case",
    "2. School Cafeteria",
    "3. School Courtyard & Gate (3D Trees)",
    "4. Nana's Kitchen & 1985 Trophy",
    "5. Kyle's Mansion (20 Chairs & Cake)",
    "6. Antivirus Boss: THE TRIAL + PE Cart"
)

$cols = 3; $rows = 2; $tw = 640; $th = 360; $pad = 14
$w = $cols * $tw + ($cols + 1) * $pad
$h = $rows * $th + ($rows + 1) * $pad
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(255, 14, 16, 24))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$bgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(195, 8, 12, 22))
$fgLbl = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 252, 190, 40))

for ($i = 0; $i -lt $names.Count; $i++) {
    $fp = Join-Path $dir $names[$i]
    if (-not (Test-Path $fp)) { continue }
    $c = $i % $cols; $r = [Math]::Floor($i / $cols)
    $x = $pad + $c * ($tw + $pad); $y = $pad + $r * ($th + $pad)
    $im = [System.Drawing.Image]::FromFile($fp)
    $g.DrawImage($im, $x, $y, $tw, $th)
    $im.Dispose()
    $g.FillRectangle($bgLbl, $x + 6, $y + 6, 360, 30)
    $g.DrawString($labels[$i], $font, $fgLbl, $x + 12, $y + 9)
}

$out = Join-Path $dir "player2_sets_sheet.png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$font.Dispose(); $bgLbl.Dispose(); $fgLbl.Dispose(); $g.Dispose(); $bmp.Dispose()
Write-Output "SETS SHEET OK: $out"
