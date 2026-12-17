Add-Type -AssemblyName System.Drawing
$files = @("c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0014.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0052.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0084.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0118.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0150.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0178.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0200.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0222.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0236.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0276.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0328.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board\frame_0368.png")
$labels = @("f=14", "f=52", "f=84", "f=118", "f=150", "f=178", "f=200", "f=222", "f=236", "f=276", "f=328", "f=368")
$cols = 4
$rows = [int][Math]::Ceiling($files.Count / [double]$cols)
$tw = 270; $th = 480; $pad = 10
$W = $cols * $tw + ($cols + 1) * $pad
$H = $rows * $th + ($rows + 1) * $pad
$bmp = New-Object System.Drawing.Bitmap($W, $H)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18, 20, 26))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Consolas", 16, [System.Drawing.FontStyle]::Bold)
$bgBr = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(190, 0, 0, 0))
$fgBr = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 224, 90))
for ($i = 0; $i -lt $files.Count; $i++) {
    if (!(Test-Path $files[$i])) { continue }
    $c = $i % $cols; $r = [int][Math]::Floor($i / $cols)
    $x = $pad + $c * ($tw + $pad); $y = $pad + $r * ($th + $pad)
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $g.DrawImage($img, $x, $y, $tw, $th)
    $img.Dispose()
    $g.FillRectangle($bgBr, $x + 6, $y + 6, 92, 28)
    $g.DrawString($labels[$i], $font, $fgBr, ($x + 12), ($y + 9))
}
$g.Dispose()
$outPath = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\board_sheet.png"
$bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Write-Output "STITCHED BOARD: $outPath"
