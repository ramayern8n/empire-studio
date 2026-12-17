Add-Type -AssemblyName System.Drawing
$files = @('c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f014.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f042.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f076.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f118.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f144.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f169.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f202.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f232.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f256.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f286.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f293.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f304.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f336.png','c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board\f368.png')
$cols = 7
$rows = [Math]::Ceiling($files.Count / $cols)
$tw = 270; $th = 480
$bmp = New-Object System.Drawing.Bitmap ($cols * $tw), ($rows * $th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(255, 16, 18, 24))
$font = New-Object System.Drawing.Font "Consolas", 18, ([System.Drawing.FontStyle]::Bold)
$brBg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(195, 0, 0, 0))
$brTxt = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 230, 80))
for ($i = 0; $i -lt $files.Count; $i++) {
    $c = $i % $cols
    $r = [Math]::Floor($i / $cols)
    $img = [System.Drawing.Image]::FromFile($files[$i])
    $g.DrawImage($img, $c * $tw, $r * $th, $tw, $th)
    $img.Dispose()
    $lbl = [System.IO.Path]::GetFileNameWithoutExtension($files[$i])
    $g.FillRectangle($brBg, $c * $tw + 6, $r * $th + 6, 128, 30)
    $g.DrawString($lbl, $font, $brTxt, ($c * $tw + 12), ($r * $th + 8))
}
$g.Dispose()
$bmp.Save('c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\board_sheet.png', [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
