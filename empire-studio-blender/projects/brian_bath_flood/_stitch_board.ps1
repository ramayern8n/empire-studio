
Add-Type -AssemblyName System.Drawing
$files = @("C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_020.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_056.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_070.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_100.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_112.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_128.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_136.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_142.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_150.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_160.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_176.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_196.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_226.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_246.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_262.png", "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board\board_300.png"); $labels = @("F020", "F056", "F070", "F100", "F112", "F128", "F136", "F142", "F150", "F160", "F176", "F196", "F226", "F246", "F262", "F300")
$cols = 8; $rows = 2; $tw = 240; $th = 427
$bmp = New-Object System.Drawing.Bitmap ($cols*$tw), ($rows*$th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18,18,22))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
$bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185,0,0,0))
for ($i=0; $i -lt $files.Count; $i++) {
  if (Test-Path $files[$i]) {
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $cx = ($i % $cols)*$tw; $cy = [math]::Floor($i / $cols)*$th
    $g.DrawImage($img, $cx, $cy, $tw, $th)
    $g.FillRectangle($bg, $cx+6, $cy+6, 70, 26)
    $g.DrawString($labels[$i], $font, [System.Drawing.Brushes]::Yellow, $cx+10, $cy+7)
    $img.Dispose()
  }
}
$bmp.Save("C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\board_sheet.png", [System.Drawing.Imaging.ImageFormat]::Png)
