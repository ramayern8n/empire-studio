Add-Type -AssemblyName System.Drawing
$texDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\sets\textures"
New-Item -ItemType Directory -Force $texDir | Out-Null

function New-Img($w, $h, $bg) {
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $gfx.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $gfx.Clear($bg)
    return @($bmp, $gfx)
}
function Put-Txt($gfx, $text, $fontName, $size, $bold, $col, $cx, $cy) {
    $fs = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $f = New-Object System.Drawing.Font($fontName, $size, $fs, [System.Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $b = New-Object System.Drawing.SolidBrush($col)
    $gfx.DrawString($text, $f, $b, [float]$cx, [float]$cy, $sf)
    $b.Dispose(); $f.Dispose(); $sf.Dispose()
}

# 1. SCHOOL BUS HEADER SIGN ("SCHOOL BUS")
$cv = New-Img 1024 220 ([System.Drawing.Color]::FromArgb(255, 245, 174, 10)); $bmp=$cv[0]; $g=$cv[1]
$penB = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 10); $g.DrawRectangle($penB, 14, 14, 996, 192); $penB.Dispose()
Put-Txt $g "SCHOOL BUS" "Impact" 142 $false ([System.Drawing.Color]::Black) 512 114
$bmp.Save("$texDir\bus_header_sign.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 2. SCHOOL BUS SIDE LETTERING ("EMPIRE UNIFIED SCHOOL DISTRICT  #42")
$cv = New-Img 1400 220 ([System.Drawing.Color]::FromArgb(255, 244, 172, 12)); $bmp=$cv[0]; $g=$cv[1]
$brBlk = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 20, 22, 26))
$g.FillRectangle($brBlk, 0, 0, 1400, 26); $g.FillRectangle($brBlk, 0, 194, 1400, 26); $brBlk.Dispose()
Put-Txt $g "EMPIRE UNIFIED SCHOOL DISTRICT   ·   BUS 42" "Impact" 62 $false ([System.Drawing.Color]::FromArgb(255, 18, 20, 24)) 700 112
$bmp.Save("$texDir\bus_side_sign.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 3. SCHOOL BUS OCTAGONAL STOP SIGN
$cv = New-Img 512 512 ([System.Drawing.Color]::Transparent); $bmp=$cv[0]; $g=$cv[1]
$pts = New-Object System.Drawing.PointF[] 8
for ($i = 0; $i -lt 8; $i++) {
    $ang = ([math]::PI / 8.0) + $i * ([math]::PI / 4.0)
    $pts[$i] = New-Object System.Drawing.PointF ([float](256 + 236 * [math]::Cos($ang))), ([float](256 + 236 * [math]::Sin($ang)))
}
$brW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$g.FillPolygon($brW, $pts); $brW.Dispose()
$ptsIn = New-Object System.Drawing.PointF[] 8
for ($i = 0; $i -lt 8; $i++) {
    $ang = ([math]::PI / 8.0) + $i * ([math]::PI / 4.0)
    $ptsIn[$i] = New-Object System.Drawing.PointF ([float](256 + 216 * [math]::Cos($ang))), ([float](256 + 216 * [math]::Sin($ang)))
}
$brR = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 208, 22, 30))
$g.FillPolygon($brR, $ptsIn); $brR.Dispose()
Put-Txt $g "STOP" "Impact" 158 $false ([System.Drawing.Color]::White) 256 262
$bmp.Save("$texDir\bus_stop_sign.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 4. BEDROOM POSTER 1: RETRO ARCADE 1985 (FORESHADOWING NANA!)
$cv = New-Img 600 840 ([System.Drawing.Color]::FromArgb(255, 16, 14, 42)); $bmp=$cv[0]; $g=$cv[1]
$br1 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 86, 26, 142))
$g.FillEllipse($br1, 80, 150, 440, 440); $br1.Dispose()
$penG = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 48, 232, 255), 4)
for ($yy = 560; $yy -lt 810; $yy += 30) { $g.DrawLine($penG, 24, $yy, 576, $yy) }
$penG.Dispose()
Put-Txt $g "STAR ARCADE" "Impact" 82 $false ([System.Drawing.Color]::FromArgb(255, 255, 200, 48)) 300 130
Put-Txt $g "LEVEL UP!" "Impact" 76 $false ([System.Drawing.Color]::FromArgb(255, 48, 232, 255)) 300 355
Put-Txt $g "HIGH SCORE 1985" "Consolas" 36 $true ([System.Drawing.Color]::White) 300 455
$bmp.Save("$texDir\bedroom_poster_arcade.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 5. BEDROOM POSTER 2: SPACE EXPLORER ("practicing for space!" gag tie-in!)
$cv = New-Img 600 840 ([System.Drawing.Color]::FromArgb(255, 8, 16, 36)); $bmp=$cv[0]; $g=$cv[1]
$brP = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 46, 128, 218))
$g.FillEllipse($brP, 130, 210, 340, 340); $brP.Dispose()
$penR = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 255, 198, 60), 10)
$g.DrawEllipse($penR, 55, 330, 490, 110); $penR.Dispose()
Put-Txt $g "ORBIT ZERO" "Impact" 86 $false ([System.Drawing.Color]::White) 300 120
Put-Txt $g "EXPLORE THE UNKNOWN" "Consolas" 30 $true ([System.Drawing.Color]::FromArgb(255, 130, 224, 255)) 300 710
$bmp.Save("$texDir\bedroom_poster_space.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 6. BEDROOM DUAL PC MONITOR SCREEN
$cv = New-Img 1024 576 ([System.Drawing.Color]::FromArgb(255, 12, 18, 34)); $bmp=$cv[0]; $g=$cv[1]
$brM = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 26, 40, 74))
$g.FillRectangle($brM, 36, 36, 620, 480); $g.FillRectangle($brM, 680, 36, 308, 224); $g.FillRectangle($brM, 680, 284, 308, 232); $brM.Dispose()
Put-Txt $g "EMPIRE QUEST RPG" "Impact" 58 $false ([System.Drawing.Color]::FromArgb(255, 64, 232, 255)) 346 210
Put-Txt $g "PRESS START" "Consolas" 34 $true ([System.Drawing.Color]::FromArgb(255, 255, 206, 56)) 346 310
Put-Txt $g "ONLINE: JOSH" "Consolas" 28 $true ([System.Drawing.Color]::FromArgb(255, 80, 255, 150)) 834 148
Put-Txt $g "STATS // 100%" "Consolas" 26 $true ([System.Drawing.Color]::White) 834 400
$bmp.Save("$texDir\bedroom_pc_screen.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 7. HALLWAY TROPHY CASE 2024 CHAMPIONSHIP PHOTO (Foreshadowing deleted student!)
$cv = New-Img 720 480 ([System.Drawing.Color]::FromArgb(255, 28, 38, 62)); $bmp=$cv[0]; $g=$cv[1]
$brGold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 232, 184, 48))
$g.FillRectangle($brGold, 0, 0, 720, 62); $brGold.Dispose()
Put-Txt $g "EMPIRE HIGH  ·  2024 CHAMPIONS" "Impact" 36 $false ([System.Drawing.Color]::FromArgb(255, 20, 24, 36)) 360 32
# Stylized team silhouettes + 1 GLITCHED WIREFRAME SILHOUETTE on the right!
$brS = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 210, 220, 235))
foreach ($px in 150, 270, 390) {
    $g.FillRectangle($brS, $px - 32, 210, 64, 150)
    $g.FillEllipse($brS, $px - 26, 145, 52, 52)
}
$brS.Dispose()
$penGl = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 50, 230, 255), 4)
$penGl.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$g.DrawRectangle($penGl, 510, 210, 64, 150); $g.DrawRectangle($penGl, 516, 148, 52, 52); $penGl.Dispose()
Put-Txt $g "[ DATA CORRUPTED ]" "Consolas" 24 $true ([System.Drawing.Color]::FromArgb(255, 50, 230, 255)) 542 415
$bmp.Save("$texDir\trophy_photo_2024.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

Write-Output "ALL 7 FILM-GRADE 2K TEXTURES GENERATED OK"
