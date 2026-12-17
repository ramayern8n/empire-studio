Add-Type -AssemblyName System.Drawing
$hudDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_open\hud_textures"
New-Item -ItemType Directory -Force $hudDir | Out-Null

function New-Canvas($w, $h) {
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.Clear([System.Drawing.Color]::Transparent)
    return @($bmp, $g)
}
function Draw-Txt($g, $text, $fontName, $size, $bold, $color, $cx, $cy, $align="Center") {
    $style = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $font = New-Object System.Drawing.Font($fontName, $size, $style, [System.Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = if ($align -eq "Left") { [System.Drawing.StringAlignment]::Near } else { [System.Drawing.StringAlignment]::Center }
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.DrawString($text, $font, $brush, [float]$cx, [float]$cy, $sf)
    $brush.Dispose(); $font.Dispose(); $sf.Dispose()
}
function Draw-Frame($g, $w, $h, $acc, $bg) {
    $pad = 24
    $b = New-Object System.Drawing.SolidBrush($bg); $g.FillRectangle($b, $pad, $pad, $w - 2*$pad, $h - 2*$pad); $b.Dispose()
    $sp = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(22, $acc.R, $acc.G, $acc.B), 2)
    for ($y = $pad + 8; $y -lt ($h - $pad - 8); $y += 8) { $g.DrawLine($sp, $pad + 6, $y, $w - $pad - 6, $y) }
    $sp.Dispose()
    $bp = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, $acc.R, $acc.G, $acc.B), 8)
    $g.DrawRectangle($bp, $pad, $pad, $w - 2*$pad, $h - 2*$pad); $bp.Dispose()
}

$cyan = [System.Drawing.Color]::FromArgb(255, 45, 225, 255)
$red  = [System.Drawing.Color]::FromArgb(255, 255, 50, 72)
$gold = [System.Drawing.Color]::FromArgb(255, 252, 196, 40)
$grn  = [System.Drawing.Color]::FromArgb(255, 58, 255, 118)

# 1. Brian Status Window (Block 2)
$p = New-Canvas 1024 720; $bmp=$p[0]; $g=$p[1]
Draw-Frame $g 1024 720 $cyan ([System.Drawing.Color]::FromArgb(195, 6, 22, 46))
Draw-Txt $g "PLAYER 2  ·  BRIAN  (LV. 1)" "Segoe UI" 48 $true ([System.Drawing.Color]::White) 512 92
Draw-Txt $g "STR: 3     |     SPD: 4  ->  9 (+5)" "Consolas" 42 $true $cyan 512 210
Draw-Txt $g "CHA: 2     |     INT: 12" "Consolas" 42 $true ([System.Drawing.Color]::FromArgb(255, 225, 248, 255)) 512 290
Draw-Txt $g "HUMANITY : 100%" "Consolas" 40 $true $grn 512 390
Draw-Txt $g "[ BOND : LOCKED ??? ]" "Consolas" 38 $true ([System.Drawing.Color]::FromArgb(200, 150, 165, 185)) 512 505
Draw-Txt $g "DAILY QUEST: 50 PUSH-UPS  (PENALTY: ZAP!)" "Segoe UI" 32 $true ([System.Drawing.Color]::FromArgb(255, 255, 160, 165)) 512 615
$bmp.Save("$hudDir\ep1_status_brian.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 2. Kyle Red Player 1 Reveal Window (Block 2 Cliffhanger!)
$p = New-Canvas 1024 460; $bmp=$p[0]; $g=$p[1]
Draw-Frame $g 1024 460 $red ([System.Drawing.Color]::FromArgb(205, 42, 6, 14))
Draw-Txt $g "[ APPRAISE RESULT ]" "Consolas" 34 $true ([System.Drawing.Color]::FromArgb(255, 255, 160, 170)) 512 88
Draw-Txt $g "KYLE  ·  PLAYER 1" "Impact" 88 $false ([System.Drawing.Color]::White) 512 198
Draw-Txt $g "LEVEL 38   |   HUMANITY: 12%" "Consolas" 44 $true $red 512 318
Draw-Txt $g "THREAT LEVEL: EXTREME" "Segoe UI" 32 $true ([System.Drawing.Color]::FromArgb(255, 255, 210, 215)) 512 394
$bmp.Save("$hudDir\ep1_appraise_kyle.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 3. Golden Bond Party Invite + Best Friends Skill (Block 8 Climax!)
$p = New-Canvas 1120 500; $bmp=$p[0]; $g=$p[1]
Draw-Frame $g 1120 500 $gold ([System.Drawing.Color]::FromArgb(205, 38, 26, 6))
Draw-Txt $g "UNAUTHORIZED CO-OP SKILL UNLOCKED" "Segoe UI" 38 $true $gold 512 105
Draw-Txt $g "BEST FRIENDS" "Impact" 135 $false ([System.Drawing.Color]::White) 560 250
Draw-Txt $g "PARTY: BRIAN + KYLE   |   DIVIDE BY ZERO" "Consolas" 36 $true ([System.Drawing.Color]::FromArgb(255, 255, 235, 165)) 560 398
$bmp.Save("$hudDir\ep1_bond_bestfriends.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# 4. Nana's Vintage 1985 8-Bit Green PLAYER ZERO Window (Block 9 Ending Hook!)
$p = New-Canvas 1120 480; $bmp=$p[0]; $g=$p[1]
Draw-Frame $g 1120 480 $grn ([System.Drawing.Color]::FromArgb(215, 4, 24, 10))
Draw-Txt $g "SYS_1985  //  ARCADE_OS v0.9" "Consolas" 32 $true $grn 560 92
Draw-Txt $g "PLAYER ZERO DETECTED" "Consolas" 72 $true ([System.Drawing.Color]::White) 560 206
Draw-Txt $g "WELCOME BACK." "Consolas" 52 $true $grn 560 302
Draw-Txt $g "SCHOOLWIDE ROLLOUT: 48 HOURS" "Consolas" 34 $true ([System.Drawing.Color]::FromArgb(255, 255, 230, 110)) 560 395
$bmp.Save("$hudDir\ep1_nana_player0.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

Write-Output "EP1 FULL HUD PACK GENERATED OK"
