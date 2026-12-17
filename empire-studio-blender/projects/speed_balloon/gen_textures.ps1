Add-Type -AssemblyName System.Drawing
$outDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_balloon\textures"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Make-Graphics($bmp) {
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    return $g
}

# 1. Green Soccer Pitch Carpet Texture (matching hook-6.mp4!)
$b1 = New-Object System.Drawing.Bitmap 1024, 1024
$g1 = Make-Graphics $b1
$rng = New-Object System.Random 42
# Alternating lush pitch turf stripes
for ($i = 0; $i -lt 8; $i++) {
    $col = if ($i % 2 -eq 0) { [System.Drawing.Color]::FromArgb(255, 58, 108, 42) } else { [System.Drawing.Color]::FromArgb(255, 48, 94, 35) }
    $br = New-Object System.Drawing.SolidBrush $col
    $g1.FillRectangle($br, 0, $i * 128, 1024, 128)
    $br.Dispose()
}
# Subtle carpet tuft speckle
for ($n = 0; $n -lt 22000; $n++) {
    $x = $rng.Next(0, 1024); $y = $rng.Next(0, 1024)
    $v = $rng.Next(-16, 18)
    $c = [System.Drawing.Color]::FromArgb(60, [Math]::Max(0, [Math]::Min(255, 55 + $v)), [Math]::Max(0, [Math]::Min(255, 105 + $v)), [Math]::Max(0, [Math]::Min(255, 40 + $v)))
    $b1.SetPixel($x, $y, $c)
}
# White field chalk lines
$penW = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(230, 242, 245, 238)), 10
$g1.DrawRectangle($penW, 48, 48, 928, 928)
$g1.DrawLine($penW, 48, 512, 976, 512)
$g1.DrawEllipse($penW, 384, 384, 256, 256)
$g1.DrawRectangle($penW, 256, 48, 512, 180)
$g1.DrawRectangle($penW, 256, 796, 512, 180)
$brW = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(240, 245, 245, 240))
$g1.FillEllipse($brW, 500, 500, 24, 24)
$penW.Dispose(); $brW.Dispose(); $g1.Dispose()
$b1.Save("$outDir\speed_carpet_pitch.png", [System.Drawing.Imaging.ImageFormat]::Png)
$b1.Dispose()

# 2. Glowing Anime Straw-Hat Frame over Speed's Bed (hook-6.mp4 iconic wall frame!)
$b2 = New-Object System.Drawing.Bitmap 1024, 1024
$g2 = Make-Graphics $b2
$g2.Clear([System.Drawing.Color]::FromArgb(255, 242, 246, 252))
# Soft cool studio radial glow behind portrait
$pth = New-Object System.Drawing.Drawing2D.GraphicsPath
$pth.AddEllipse(-60, -60, 1144, 1144)
$pgb = New-Object System.Drawing.Drawing2D.PathGradientBrush $pth
$pgb.CenterColor = [System.Drawing.Color]::FromArgb(255, 255, 255, 255)
$pgb.SurroundColors = @([System.Drawing.Color]::FromArgb(255, 200, 224, 250))
$g2.FillRectangle($pgb, 0, 0, 1024, 1024)
# Glowing LED border
$penLed = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 120, 220, 255)), 32
$g2.DrawRectangle($penLed, 18, 18, 988, 988)
$penLed2 = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 255, 255, 255)), 12
$g2.DrawRectangle($penLed2, 22, 22, 980, 980)
# Straw hat brim & dome
$brHat = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 236, 198, 92))
$brBand = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 210, 38, 38))
$penInk = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 25, 25, 32)), 10
$g2.FillEllipse($brHat, 120, 210, 784, 240)
$g2.DrawEllipse($penInk, 120, 210, 784, 240)
$g2.FillPie($brHat, 270, 110, 484, 340, 180, 180)
$g2.DrawArc($penInk, 270, 110, 484, 340, 180, 180)
$g2.FillRectangle($brBand, 278, 238, 468, 56)
$g2.DrawRectangle($penInk, 278, 238, 468, 56)
# Face + spiky dark hair
$brSkin = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 248, 216, 192))
$brHair = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 26, 26, 34))
$g2.FillEllipse($brSkin, 310, 310, 404, 480)
$g2.DrawEllipse($penInk, 310, 310, 404, 480)
# Spiky bangs
$hairPts = @(
    (New-Object System.Drawing.Point 290, 350), (New-Object System.Drawing.Point 350, 460),
    (New-Object System.Drawing.Point 395, 380), (New-Object System.Drawing.Point 450, 480),
    (New-Object System.Drawing.Point 512, 370), (New-Object System.Drawing.Point 575, 480),
    (New-Object System.Drawing.Point 630, 380), (New-Object System.Drawing.Point 675, 460),
    (New-Object System.Drawing.Point 735, 350), (New-Object System.Drawing.Point 690, 290),
    (New-Object System.Drawing.Point 334, 290)
)
$g2.FillPolygon($brHair, $hairPts)
# Big happy anime eyes & iconic huge grin!
$brW2 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::White)
$g2.FillEllipse($brW2, 380, 470, 88, 92); $g2.DrawEllipse($penInk, 380, 470, 88, 92)
$g2.FillEllipse($brW2, 556, 470, 88, 92); $g2.DrawEllipse($penInk, 556, 470, 88, 92)
$g2.FillEllipse($brHair, 412, 500, 34, 36); $g2.FillEllipse($brHair, 580, 500, 34, 36)
# Iconic cheeky scar under left eye
$penScar = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 110, 50, 48)), 7
$g2.DrawArc($penScar, 552, 565, 86, 40, 10, 155)
# Huge gleaming white grin!
$g2.FillPie($brW2, 372, 560, 280, 175, 0, 180)
$g2.DrawPie($penInk, 372, 560, 280, 175, 0, 180)
$g2.DrawLine($penInk, 380, 680, 644, 680)
$g2.Dispose(); $b2.Save("$outDir\speed_anime_frame.png", [System.Drawing.Imaging.ImageFormat]::Png); $b2.Dispose()

# 3. Side Wall Neon Panel: "ISHOWSPEED" + Giant Fiery "7" (matching hook-6.mp4!)
$b3 = New-Object System.Drawing.Bitmap 1024, 1024
$g3 = Make-Graphics $b3
$g3.Clear([System.Drawing.Color]::FromArgb(255, 14, 12, 18))
# Red/orange fiery neon glow panel
$brPanel = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Point 0, 220), (New-Object System.Drawing.Point 1024, 1024), ([System.Drawing.Color]::FromArgb(255, 220, 34, 36)), ([System.Drawing.Color]::FromArgb(255, 255, 128, 22))
$g3.FillRectangle($brPanel, 70, 230, 884, 720)
$penRedGlow = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 255, 65, 85)), 24
$g3.DrawRectangle($penRedGlow, 70, 230, 884, 720)
# Top neon box "ISHOWSPEED"
$brTopBox = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 24, 14, 22))
$g3.FillRectangle($brTopBox, 60, 45, 904, 145)
$penCyan = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 255, 85, 60)), 14
$g3.DrawRectangle($penCyan, 60, 45, 904, 145)
$fTitle = New-Object System.Drawing.Font "Impact", 82, ([System.Drawing.FontStyle]::Bold)
$sf = New-Object System.Drawing.StringFormat
$sf.Alignment = [System.Drawing.StringAlignment]::Center; $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
$brNeonTxt = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 244, 210))
$g3.DrawString("ISHOWSPEED", $fTitle, $brNeonTxt, (New-Object System.Drawing.RectangleF 60, 45, 904, 145), $sf)
# Giant Iconic "7" in center
$fSeven = New-Object System.Drawing.Font "Impact", 440, ([System.Drawing.FontStyle]::Bold)
$brDark7 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 18, 12, 16))
$brGold7 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 185, 30))
$g3.DrawString("7", $fSeven, $brDark7, (New-Object System.Drawing.RectangleF 90, 260, 884, 680), $sf)
$g3.DrawString("7", $fSeven, $brGold7, (New-Object System.Drawing.RectangleF 70, 240, 884, 680), $sf)
$g3.Dispose(); $b3.Save("$outDir\speed_neon_wall.png", [System.Drawing.Imaging.ImageFormat]::Png); $b3.Dispose()

# 4. Framed Portugal #7 Jersey Poster
$b4 = New-Object System.Drawing.Bitmap 512, 640
$g4 = Make-Graphics $b4
$g4.Clear([System.Drawing.Color]::FromArgb(255, 18, 18, 22))
$brJer = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 198, 26, 30))
$brGrn = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 18, 118, 54))
# Torso + sleeves
$g4.FillRectangle($brJer, 116, 130, 280, 390)
$g4.FillPolygon($brJer, @((New-Object System.Drawing.Point 116, 130),(New-Object System.Drawing.Point 44, 230),(New-Object System.Drawing.Point 96, 285),(New-Object System.Drawing.Point 116, 250)))
$g4.FillPolygon($brJer, @((New-Object System.Drawing.Point 396, 130),(New-Object System.Drawing.Point 468, 230),(New-Object System.Drawing.Point 416, 285),(New-Object System.Drawing.Point 396, 250)))
$g4.FillRectangle($brGrn, 116, 488, 280, 32)
$f7s = New-Object System.Drawing.Font "Impact", 185, ([System.Drawing.FontStyle]::Bold)
$fNm = New-Object System.Drawing.Font "Impact", 46, ([System.Drawing.FontStyle]::Bold)
$brW4 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 248, 240, 200))
$g4.DrawString("RONALDO", $fNm, $brW4, (New-Object System.Drawing.RectangleF 96, 155, 320, 68), $sf)
$g4.DrawString("7", $f7s, $brW4, (New-Object System.Drawing.RectangleF 96, 225, 320, 260), $sf)
$g4.Dispose(); $b4.Save("$outDir\speed_jersey_frame.png", [System.Drawing.Imaging.ImageFormat]::Png); $b4.Dispose()

# 5. Stadium Pitch-Side LED Ad Boards (wide 2048x256)
$b5 = New-Object System.Drawing.Bitmap 2048, 256
$g5 = Make-Graphics $b5
$g5.Clear([System.Drawing.Color]::FromArgb(255, 12, 22, 46))
$brGrad = New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Point 0, 0), (New-Object System.Drawing.Point 2048, 0), ([System.Drawing.Color]::FromArgb(255, 16, 52, 138)), ([System.Drawing.Color]::FromArgb(255, 168, 24, 38))
$g5.FillRectangle($brGrad, 0, 14, 2048, 228)
$fAd = New-Object System.Drawing.Font "Impact", 96, ([System.Drawing.FontStyle]::Bold)
$brGold5 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 220, 80))
$brW5 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::White)
$g5.DrawString("EMPIRE CUP", $fAd, $brW5, (New-Object System.Drawing.RectangleF 30, 35, 620, 185), $sf)
$g5.DrawString("CR7  •  LIVE", $fAd, $brGold5, (New-Object System.Drawing.RectangleF 700, 35, 660, 185), $sf)
$g5.DrawString("EMPIRE STUDIOS", $fAd, $brW5, (New-Object System.Drawing.RectangleF 1380, 35, 640, 185), $sf)
$g5.Dispose(); $b5.Save("$outDir\stadium_ad_boards.png", [System.Drawing.Imaging.ImageFormat]::Png); $b5.Dispose()

# 6. Air Pump MAX PSI Warning Gauge Texture (512x512, transparent outside circle!)
$b6 = New-Object System.Drawing.Bitmap 512, 512
$g6 = Make-Graphics $b6
$g6.Clear([System.Drawing.Color]::FromArgb(0, 0, 0, 0))
$brBg6 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 28, 6, 6))
$g6.FillEllipse($brBg6, 12, 12, 488, 488)
$penRed6 = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255, 255, 45, 35)), 26
$g6.DrawEllipse($penRed6, 22, 22, 468, 468)
$fMax = New-Object System.Drawing.Font "Impact", 128, ([System.Drawing.FontStyle]::Bold)
$fPsi = New-Object System.Drawing.Font "Impact", 68, ([System.Drawing.FontStyle]::Bold)
$brGlow6 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 85, 50))
$brW6 = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 240, 215))
$g6.DrawString("MAX", $fMax, $brGlow6, (New-Object System.Drawing.RectangleF 36, 92, 440, 165), $sf)
$g6.DrawString("999 PSI", $fPsi, $brW6, (New-Object System.Drawing.RectangleF 36, 268, 440, 120), $sf)
$g6.Dispose(); $b6.Save("$outDir\pump_gauge_max.png", [System.Drawing.Imaging.ImageFormat]::Png); $b6.Dispose()

"ALL_TEXTURES_OK"
