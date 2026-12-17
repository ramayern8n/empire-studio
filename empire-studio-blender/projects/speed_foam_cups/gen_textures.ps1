# Generate crisp 2K textures for `speed_foam_cups` via .NET System.Drawing (< 1s, 0 external deps)
Add-Type -AssemblyName System.Drawing
$outDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_foam_cups\textures"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function New-SolidBrush($r,$g,$b,$a=255) { New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb($a,$r,$g,$b)) }
function New-Pen($r,$g,$b,$w=4,$a=255) { New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb($a,$r,$g,$b), $w) }

# 1. Festive red & white snowflake tablecloth (matches hook-2.mp4!)
$bmp = New-Object System.Drawing.Bitmap(2048, 2048)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.Clear([System.Drawing.Color]::FromArgb(245, 240, 234))

# Subtle linen weave lines
$pWeave = New-Pen 232 225 218 2 110
for ($i = 0; $i -lt 2048; $i += 16) {
    $g.DrawLine($pWeave, $i, 0, $i, 2048)
    $g.DrawLine($pWeave, 0, $i, 2048, $i)
}

# Rich crimson festive runner bands (top & bottom border matching hook-2.mp4!)
$brRed = New-SolidBrush 178 24 32
$brDarkRed = New-SolidBrush 132 16 22
$g.FillRectangle($brRed, 0, 220, 2048, 300)
$g.FillRectangle($brRed, 0, 1528, 2048, 300)
$g.FillRectangle($brDarkRed, 0, 205, 2048, 16)
$g.FillRectangle($brDarkRed, 0, 520, 2048, 16)
$g.FillRectangle($brDarkRed, 0, 1512, 2048, 16)
$g.FillRectangle($brDarkRed, 0, 1828, 2048, 16)

# Draw crisp white snowflakes & pine motifs along the red bands + red stars on white field
$pWhite = New-Pen 248 245 240 9
$pWhiteThin = New-Pen 248 245 240 5
$pRedThin = New-Pen 178 24 32 6

function Draw-Snowflake($gfx, $penMain, $penSub, $cx, $cy, $rad) {
    for ($k = 0; $k -lt 6; $k++) {
        $ang = $k * [Math]::PI / 3.0
        $x2 = $cx + [Math]::Cos($ang) * $rad
        $y2 = $cy + [Math]::Sin($ang) * $rad
        $gfx.DrawLine($penMain, [float]$cx, [float]$cy, [float]$x2, [float]$y2)
        $mx = $cx + [Math]::Cos($ang) * ($rad * 0.62)
        $my = $cy + [Math]::Sin($ang) * ($rad * 0.62)
        foreach ($dAng in @(-0.65, 0.65)) {
            $bx = $mx + [Math]::Cos($ang + $dAng) * ($rad * 0.28)
            $by = $my + [Math]::Sin($ang + $dAng) * ($rad * 0.28)
            $gfx.DrawLine($penSub, [float]$mx, [float]$my, [float]$bx, [float]$by)
        }
    }
}

foreach ($bandY in @(370, 1678)) {
    for ($sx = 128; $sx -lt 2048; $sx += 256) {
        Draw-Snowflake $g $pWhite $pWhiteThin $sx $bandY 92
        $g.FillEllipse((New-SolidBrush 248 245 240), ($sx + 128 - 14), ($bandY - 14), 28, 28)
    }
}
for ($sx = 192; $sx -lt 2048; $sx += 384) {
    Draw-Snowflake $g $pRedThin $pRedThin $sx 670 52
    Draw-Snowflake $g $pRedThin $pRedThin $sx 1378 52
}
$bmp.Save("$outDir\tablecloth_festive.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

# 2. Diagonal striped straw textures (yellow & white + green & white)
function Make-StrawTex($path, $r, $gr, $b) {
    $sb = New-Object System.Drawing.Bitmap(512, 512)
    $sg = [System.Drawing.Graphics]::FromImage($sb)
    $sg.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $sg.Clear([System.Drawing.Color]::FromArgb(250, 249, 244))
    $pCol = New-Pen $r $gr $b 42
    for ($k = -512; $k -lt 1024; $k += 96) {
        $sg.DrawLine($pCol, $k, 0, ($k + 512), 512)
    }
    $sb.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $sg.Dispose(); $sb.Dispose()
}
Make-StrawTex "$outDir\straw_yellow.png" 250 214 28
Make-StrawTex "$outDir\straw_green.png" 54 176 74

# 3. Giant Mega Mug #7 Portugal Collector Wrap (glossy crimson + dark green + giant gold '7'!)
$mb = New-Object System.Drawing.Bitmap(2048, 1024)
$mg = [System.Drawing.Graphics]::FromImage($mb)
$mg.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$mg.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$mg.Clear([System.Drawing.Color]::FromArgb(182, 16, 26))
# Lower dark Portugal green band + gold trim stripes
$mg.FillRectangle((New-SolidBrush 14 96 52), 0, 720, 2048, 304)
$mg.FillRectangle((New-SolidBrush 238 190 48), 0, 692, 2048, 32)
$mg.FillRectangle((New-SolidBrush 238 190 48), 0, 80, 2048, 28)

$fBig = New-Object System.Drawing.Font("Impact", 360, [System.Drawing.FontStyle]::Bold)
$fSub = New-Object System.Drawing.Font("Impact", 74, [System.Drawing.FontStyle]::Bold)
$sf = New-Object System.Drawing.StringFormat
$sf.Alignment = [System.Drawing.StringAlignment]::Center
$sf.LineAlignment = [System.Drawing.StringAlignment]::Center

# Draw two '#7' emblems (front and back so any angle shows '#7'!)
foreach ($cx in @(512, 1536)) {
    $rectShadow = New-Object System.Drawing.RectangleF(($cx - 340 + 10), 170, 680, 420)
    $rectMain   = New-Object System.Drawing.RectangleF(($cx - 340), 160, 680, 420)
    $mg.DrawString("7", $fBig, (New-SolidBrush 60 8 12), $rectShadow, $sf)
    $mg.DrawString("7", $fBig, (New-SolidBrush 250 208 62), $rectMain, $sf)
    $rectTxt = New-Object System.Drawing.RectangleF(($cx - 420), 775, 840, 140)
    $mg.DrawString("SIUUU MAX", $fSub, (New-SolidBrush 250 218 82), $rectTxt, $sf)
}
$mb.Save("$outDir\mega_mug_wrap.png", [System.Drawing.Imaging.ImageFormat]::Png)
$mg.Dispose(); $mb.Dispose()

# 4. Mini CR7 #7 fridge magnet poster
$fb = New-Object System.Drawing.Bitmap(512, 640)
$fg = [System.Drawing.Graphics]::FromImage($fb)
$fg.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$fg.Clear([System.Drawing.Color]::FromArgb(185, 22, 30))
$fg.FillRectangle((New-SolidBrush 16 105 58), 0, 470, 512, 170)
$fg.FillRectangle((New-SolidBrush 246 202 58), 0, 456, 512, 18)
$f7 = New-Object System.Drawing.Font("Impact", 230, [System.Drawing.FontStyle]::Bold)
$fCap = New-Object System.Drawing.Font("Impact", 64, [System.Drawing.FontStyle]::Bold)
$fg.DrawString("7", $f7, (New-SolidBrush 250 214 68), (New-Object System.Drawing.RectangleF(0, 60, 512, 340)), $sf)
$fg.DrawString("GOAT", $fCap, (New-SolidBrush 255 248 232), (New-Object System.Drawing.RectangleF(0, 490, 512, 120)), $sf)
$fb.Save("$outDir\fridge_note_cr7.png", [System.Drawing.Imaging.ImageFormat]::Png)
$fg.Dispose(); $fb.Dispose()

Write-Output "Generated textures in $outDir"
Get-ChildItem $outDir | Select-Object Name, Length
