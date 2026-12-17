Add-Type -AssemblyName System.Drawing

$hudDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\hud_textures"
$setTexDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\sets\textures"
New-Item -ItemType Directory -Force $hudDir | Out-Null
New-Item -ItemType Directory -Force $setTexDir | Out-Null

function New-Canvas($w, $h) {
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.Clear([System.Drawing.Color]::Transparent)
    return @($bmp, $g)
}

function Draw-CenteredText($g, $text, $fontName, $size, $bold, $color, $cx, $cy) {
    $style = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $font = New-Object System.Drawing.Font($fontName, $size, $style, [System.Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.DrawString($text, $font, $brush, [float]$cx, [float]$cy, $sf)
    $brush.Dispose(); $font.Dispose(); $sf.Dispose()
}

function Draw-GlowText($g, $text, $fontName, $size, $bold, $glowColor, $coreColor, $cx, $cy, $rad=6) {
    for ($dx = -$rad; $dx -le $rad; $dx += 3) {
        for ($dy = -$rad; $dy -le $rad; $dy += 3) {
            if ($dx -eq 0 -and $dy -eq 0) { continue }
            Draw-CenteredText $g $text $fontName $size $bold $glowColor ($cx + $dx) ($cy + $dy)
        }
    }
    Draw-CenteredText $g $text $fontName $size $bold $coreColor $cx $cy
}

function Draw-HoloFrame($g, $w, $h, $acc, $bg) {
    $pad = 26
    $bgBrush = New-Object System.Drawing.SolidBrush($bg)
    $g.FillRectangle($bgBrush, $pad, $pad, $w - 2*$pad, $h - 2*$pad)
    $bgBrush.Dispose()

    # Scanlines
    $scanPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(24, $acc.R, $acc.G, $acc.B), 2)
    for ($y = $pad + 8; $y -lt ($h - $pad - 8); $y += 8) {
        $g.DrawLine($scanPen, $pad + 6, $y, $w - $pad - 6, $y)
    }
    $scanPen.Dispose()

    # Outer border
    $bPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, $acc.R, $acc.G, $acc.B), 8)
    $g.DrawRectangle($bPen, $pad, $pad, $w - 2*$pad, $h - 2*$pad)
    $bPen.Dispose()

    # Bright tech corner brackets
    $bl = 64
    $cCol = [System.Drawing.Color]::FromArgb(255, [Math]::Min(255, $acc.R + 140), [Math]::Min(255, $acc.G + 140), [Math]::Min(255, $acc.B + 140))
    $cPen = New-Object System.Drawing.Pen($cCol, 10)
    $corners = @(
        ,@(($pad - 4), ($pad - 4), 1, 1)
        ,@(($w - $pad + 4), ($pad - 4), -1, 1)
        ,@(($pad - 4), ($h - $pad + 4), 1, -1)
        ,@(($w - $pad + 4), ($h - $pad + 4), -1, -1)
    )
    foreach ($c in $corners) {
        $cx=$c[0]; $cy=$c[1]; $sx=$c[2]; $sy=$c[3]
        $g.DrawLine($cPen, $cx, $cy, $cx + $sx*$bl, $cy)
        $g.DrawLine($cPen, $cx, $cy, $cx, $cy + $sy*$bl)
    }
    $cPen.Dispose()
}

# 1. Countdown Clocks 00:09 .. 00:04
for ($sec = 9; $sec -ge 4; $sec--) {
    $urgent = ($sec -le 5)
    $acc = if ($urgent) { [System.Drawing.Color]::FromArgb(255, 255, 65, 85) } else { [System.Drawing.Color]::FromArgb(255, 40, 220, 255) }
    $bg  = if ($urgent) { [System.Drawing.Color]::FromArgb(185, 42, 8, 16) } else { [System.Drawing.Color]::FromArgb(180, 6, 22, 46) }
    $pair = New-Canvas 1280 560; $bmp = $pair[0]; $g = $pair[1]
    Draw-HoloFrame $g 1280 560 $acc $bg

    $pillBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(65, $acc.R, $acc.G, $acc.B))
    $pillPen   = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(220, $acc.R, $acc.G, $acc.B), 3)
    $g.FillRectangle($pillBrush, 300, 56, 680, 74)
    $g.DrawRectangle($pillPen, 300, 56, 680, 74)
    $pillBrush.Dispose(); $pillPen.Dispose()

    Draw-CenteredText $g "FINAL QUEST  ·  ARENA LOCKED" "Segoe UI" 38 $true ([System.Drawing.Color]::FromArgb(255, 235, 250, 255)) 640 94
    $glowCol = [System.Drawing.Color]::FromArgb(55, $acc.R, $acc.G, $acc.B)
    Draw-GlowText $g ("00:0" + $sec) "Consolas" 240 $true $glowCol ([System.Drawing.Color]::White) 640 296 9
    Draw-CenteredText $g "WINNER STAYS   |   LOSER IS DELETED" "Segoe UI" 34 $true ([System.Drawing.Color]::FromArgb(255, 255, 190, 195)) 640 468

    $bmp.Save("$hudDir\hud_clock_0$sec.png", [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}

# 2. Brian HP 1/100 Critical Window
$pair = New-Canvas 960 460; $bmp = $pair[0]; $g = $pair[1]
$cyan = [System.Drawing.Color]::FromArgb(255, 45, 225, 255)
Draw-HoloFrame $g 960 460 $cyan ([System.Drawing.Color]::FromArgb(190, 8, 22, 42))
Draw-CenteredText $g "PLAYER 2 : BRIAN" "Segoe UI" 46 $true ([System.Drawing.Color]::FromArgb(255, 235, 250, 255)) 280 90
$redBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(235, 255, 42, 65))
$g.FillRectangle($redBrush, 650, 56, 240, 66)
Draw-CenteredText $g "CRITICAL" "Segoe UI" 34 $true ([System.Drawing.Color]::White) 770 89
Draw-CenteredText $g "HP" "Segoe UI" 42 $true ([System.Drawing.Color]::FromArgb(255, 255, 95, 110)) 115 178
Draw-CenteredText $g "1 / 100" "Consolas" 48 $true ([System.Drawing.Color]::FromArgb(255, 255, 95, 110)) 790 178
$barBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(220, 28, 12, 18))
$barPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 255, 65, 85), 4)
$g.FillRectangle($barBg, 84, 214, 806, 58)
$g.DrawRectangle($barPen, 84, 214, 806, 58)
$g.FillRectangle($redBrush, 90, 220, 26, 46)
Draw-CenteredText $g "STATUS : DELETION IN PROGRESS..." "Consolas" 34 $true ([System.Drawing.Color]::FromArgb(255, 130, 238, 255)) 480 356
$redBrush.Dispose(); $barBg.Dispose(); $barPen.Dispose()
$bmp.Save("$hudDir\hud_hp_critical.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

# 3. System Friendly Reminder Popup
$pair = New-Canvas 1180 480; $bmp = $pair[0]; $g = $pair[1]
Draw-HoloFrame $g 1180 480 $cyan ([System.Drawing.Color]::FromArgb(200, 6, 22, 46))
$hb = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(70, 45, 225, 255))
$g.FillRectangle($hb, 60, 56, 1060, 74); $hb.Dispose()
Draw-CenteredText $g "[!]  SYSTEM FRIENDLY REMINDER" "Segoe UI" 40 $true ([System.Drawing.Color]::White) 590 94
Draw-CenteredText $g "THE LOSER WILL BE" "Segoe UI" 54 $true ([System.Drawing.Color]::FromArgb(255, 220, 245, 255)) 590 220
Draw-GlowText $g "DELETED." "Impact" 108 $false ([System.Drawing.Color]::FromArgb(65, 255, 40, 60)) ([System.Drawing.Color]::FromArgb(255, 255, 110, 125)) 590 322 8
Draw-CenteredText $g "Have a great day!  :)" "Segoe UI" 34 $false ([System.Drawing.Color]::FromArgb(255, 165, 242, 255)) 590 414
$bmp.Save("$hudDir\hud_warning_deleted.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

# 4. PLAYER 2 Title Card Slam
$pair = New-Canvas 1600 680; $bmp = $pair[0]; $g = $pair[1]
Draw-HoloFrame $g 1600 680 $cyan ([System.Drawing.Color]::FromArgb(215, 5, 14, 34))
Draw-CenteredText $g "EMPIRE STUDIOS ORIGINAL SERIES" "Segoe UI" 40 $true ([System.Drawing.Color]::FromArgb(255, 252, 190, 40)) 800 116
Draw-GlowText $g "PLAYER 2" "Impact" 245 $false ([System.Drawing.Color]::FromArgb(65, 35, 215, 255)) ([System.Drawing.Color]::White) 800 325 12
$sbB = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(65, 45, 225, 255))
$sbP = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(230, 90, 235, 255), 4)
$g.FillRectangle($sbB, 380, 505, 840, 82); $g.DrawRectangle($sbP, 380, 505, 840, 82)
$sbB.Dispose(); $sbP.Dispose()
Draw-CenteredText $g "EPISODE 1  ·  THE WEAKEST NPC" "Segoe UI" 40 $true ([System.Drawing.Color]::FromArgb(255, 230, 250, 255)) 800 546
$bmp.Save("$hudDir\hud_title_player2.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

# 5. Gym Championship Banners & Wall LED Scoreboard
$banners = @(
    @("gym_banner_finals.png", [System.Drawing.Color]::FromArgb(255, 24, 36, 66), [System.Drawing.Color]::FromArgb(255, 252, 170, 0), "DODGEBALL", "FINALS", "EMPIRE HIGH"),
    @("gym_banner_champs.png", [System.Drawing.Color]::FromArgb(255, 77, 18, 115), [System.Drawing.Color]::FromArgb(255, 252, 170, 0), "STATE", "CHAMPS", "2024 · 2025"),
    @("gym_banner_spirit.png", [System.Drawing.Color]::FromArgb(255, 143, 24, 34), [System.Drawing.Color]::White, "GO", "TITANS!", "HOME COURT")
)
foreach ($b in $banners) {
    $pair = New-Canvas 512 768; $bmp = $pair[0]; $g = $pair[1]
    $g.Clear($b[1])
    $p1 = New-Object System.Drawing.Pen($b[2], 12); $g.DrawRectangle($p1, 20, 20, 472, 728); $p1.Dispose()
    $p2 = New-Object System.Drawing.Pen([System.Drawing.Color]::White, 3); $g.DrawRectangle($p2, 36, 36, 440, 696); $p2.Dispose()
    Draw-CenteredText $g $b[3] "Impact" 76 $false ([System.Drawing.Color]::White) 256 215
    Draw-CenteredText $g $b[4] "Impact" 68 $false $b[2] 256 320
    $p3 = New-Object System.Drawing.Pen($b[2], 5); $g.DrawLine($p3, 86, 405, 426, 405); $p3.Dispose()
    Draw-CenteredText $g $b[5] "Segoe UI" 38 $true ([System.Drawing.Color]::FromArgb(255, 232, 238, 248)) 256 490
    $bmp.Save("$setTexDir\$($b[0])", [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}

# LED Scoreboard
$pair = New-Canvas 1024 384; $bmp = $pair[0]; $g = $pair[1]
$g.Clear([System.Drawing.Color]::FromArgb(255, 13, 16, 23))
$pS = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 60, 70, 89), 8); $g.DrawRectangle($pS, 10, 10, 1004, 364); $pS.Dispose()
$blk = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 4, 6, 10))
$g.FillRectangle($blk, 336, 46, 352, 168)
$g.FillRectangle($blk, 58, 114, 224, 160)
$g.FillRectangle($blk, 742, 114, 224, 160)
$blk.Dispose()
Draw-CenteredText $g "00:09" "Consolas" 122 $true ([System.Drawing.Color]::FromArgb(255, 255, 59, 48)) 512 132
Draw-CenteredText $g "FINAL ROUND" "Segoe UI" 42 $true ([System.Drawing.Color]::FromArgb(255, 252, 170, 0)) 512 278
Draw-CenteredText $g "BRIAN" "Segoe UI" 42 $true ([System.Drawing.Color]::FromArgb(255, 200, 158, 255)) 170 74
Draw-CenteredText $g "01" "Consolas" 116 $true ([System.Drawing.Color]::FromArgb(255, 56, 212, 255)) 170 198
Draw-CenteredText $g "KYLE" "Segoe UI" 42 $true ([System.Drawing.Color]::FromArgb(255, 255, 115, 115)) 854 74
Draw-CenteredText $g "38" "Consolas" 116 $true ([System.Drawing.Color]::FromArgb(255, 255, 59, 48)) 854 198
$bmp.Save("$setTexDir\gym_scoreboard.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

Write-Output "ALL HUD & GYM TEXTURES GENERATED OK"
