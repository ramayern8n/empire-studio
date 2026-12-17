
Add-Type -AssemblyName System.Drawing
$files = @("c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_018.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_054.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_078.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_098.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_132.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_176.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_206.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_234.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_264.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_318.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_354.png", "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board\board_388.png")
$labels = @("F018", "F054", "F078", "F098", "F132", "F176", "F206", "F234", "F264", "F318", "F354", "F388")
$cols = 4; $rows = 3
$tw = 360; $th = 640
$bmp = New-Object System.Drawing.Bitmap ($cols * $tw), ($rows * $th)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(18, 18, 22))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold)
$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185, 0, 0, 0))
$fgBrush = [System.Drawing.Brushes]::Yellow
for ($i = 0; $i -lt $files.Count; $i++) {
    if (Test-Path $files[$i]) {
        $img = [System.Drawing.Image]::FromFile($files[$i])
        $cx = ($i % $cols) * $tw
        $cy = [math]::Floor($i / $cols) * $th
        $g.DrawImage($img, $cx, $cy, $tw, $th)
        $g.FillRectangle($bgBrush, $cx + 8, $cy + 8, 92, 34)
        $g.DrawString($labels[$i], $font, $fgBrush, $cx + 14, $cy + 10)
        $img.Dispose()
    }
}
$bmp.Save("c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board_sheet.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Output "SHEET SAVED: c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_tea_prank\board_sheet.png"
