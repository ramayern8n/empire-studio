Add-Type -AssemblyName System.Drawing
$hudDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1\hud"
New-Item -ItemType Directory -Force $hudDir | Out-Null

function New-Canvas($w, $h) {
    $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $gfx.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $gfx.Clear([System.Drawing.Color]::Transparent)
    return @($bmp, $gfx)
}

function Draw-Txt($gfx, $text, $fontName, $size, $bold, $color, $cx, $cy, $align="Center") {
    $fstyle = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $font = New-Object System.Drawing.Font($fontName, $size, $fstyle, [System.Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = if ($align -eq "Left") { [System.Drawing.StringAlignment]::Near } elseif ($align -eq "Right") { [System.Drawing.StringAlignment]::Far } else { [System.Drawing.StringAlignment]::Center }
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $brush = New-Object System.Drawing.SolidBrush($color)
    $gfx.DrawString($text, $font, $brush, [float]$cx, [float]$cy, $sf)
    $brush.Dispose(); $font.Dispose(); $sf.Dispose()
}

# Empire Cinema 2.5 Minimalist Translucent Glass + Glowing Corner Brackets [  ]
function Draw-CinemaPanel($gfx, $w, $h, $acc, $bgColor, $pad=28, $bLen=54, $bThick=6) {
    $x0 = $pad; $y0 = $pad; $rw = $w - 2*$pad; $rh = $h - 2*$pad
    # Soft dark translucent glass backdrop (no opaque PowerPoint box!)
    $bgBrush = New-Object System.Drawing.SolidBrush($bgColor)
    $gfx.FillRectangle($bgBrush, $x0, $y0, $rw, $rh)
    $bgBrush.Dispose()

    # Ultra-faint hairline inner border + horizontal scanlines
    $hairPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(72, $acc.R, $acc.G, $acc.B), 2)
    $gfx.DrawRectangle($hairPen, $x0, $y0, $rw, $rh)
    $hairPen.Dispose()
    $scanPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(14, $acc.R, $acc.G, $acc.B), 1)
    for ($yy = $y0 + 8; $yy -lt ($y0 + $rh - 6); $yy += 7) {
        $gfx.DrawLine($scanPen, $x0 + 4, $yy, $x0 + $rw - 4, $yy)
    }
    $scanPen.Dispose()

    # Crisp glowing Cinema 2.5 corner brackets [  ]
    $bPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(250, $acc.R, $acc.G, $acc.B), $bThick)
    # Top-left
    $gfx.DrawLine($bPen, $x0, $y0, $x0 + $bLen, $y0)
    $gfx.DrawLine($bPen, $x0, $y0, $x0, $y0 + $bLen)
    # Top-right
    $gfx.DrawLine($bPen, $x0 + $rw, $y0, $x0 + $rw - $bLen, $y0)
    $gfx.DrawLine($bPen, $x0 + $rw, $y0, $x0 + $rw, $y0 + $bLen)
    # Bottom-left
    $gfx.DrawLine($bPen, $x0, $y0 + $rh, $x0 + $bLen, $y0 + $rh)
    $gfx.DrawLine($bPen, $x0, $y0 + $rh, $x0, $y0 + $rh - $bLen)
    # Bottom-right
    $gfx.DrawLine($bPen, $x0 + $rw, $y0 + $rh, $x0 + $rw - $bLen, $y0 + $rh)
    $gfx.DrawLine($bPen, $x0 + $rw, $y0 + $rh, $x0 + $rw, $y0 + $rh - $bLen)
    $bPen.Dispose()
}

function Draw-Rule($gfx, $x1, $x2, $yy, $col, $thick=2) {
    $pen = New-Object System.Drawing.Pen($col, $thick)
    $gfx.DrawLine($pen, $x1, $yy, $x2, $yy)
    $pen.Dispose()
}

$cCyan  = [System.Drawing.Color]::FromArgb(255, 48, 232, 255)
$cRed   = [System.Drawing.Color]::FromArgb(255, 255, 48, 72)
$cGold  = [System.Drawing.Color]::FromArgb(255, 255, 198, 46)
$cGreen = [System.Drawing.Color]::FromArgb(255, 68, 255, 140)
$cWhite = [System.Drawing.Color]::FromArgb(255, 245, 250, 255)
$cMuted = [System.Drawing.Color]::FromArgb(215, 168, 196, 220)
$bgBlue = [System.Drawing.Color]::FromArgb(162, 4, 16, 36)
$bgRed  = [System.Drawing.Color]::FromArgb(172, 34, 4, 12)
$bgGold = [System.Drawing.Color]::FromArgb(168, 30, 20, 4)

# --- 1. COLD OPEN COUNTDOWN CLOCKS (09..03) ---
foreach ($sec in 9,8,7,6,5,4,3) {
    $urgent = ($sec -le 5)
    $acc = if ($urgent) { $cRed } else { $cCyan }
    $bg  = if ($urgent) { $bgRed } else { $bgBlue }
    $cv = New-Canvas 1024 440; $bmp=$cv[0]; $g=$cv[1]
    Draw-CinemaPanel $g 1024 440 $acc $bg 22 48 6
    Draw-Txt $g "FINAL QUEST  //  ARENA LOCKED" "Consolas" 28 $true $acc 512 72
    Draw-Rule $g 140 884 102 ([System.Drawing.Color]::FromArgb(120, $acc.R, $acc.G, $acc.B)) 2
    Draw-Txt $g ("00:0" + $sec) "Consolas" 186 $true $cWhite 512 232
    Draw-Txt $g "WINNER STAYS   |   LOSER IS DELETED" "Segoe UI" 26 $true $cMuted 512 368
    $bmp.Save("$hudDir\hud_clock_0$sec.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
}

# --- 2. COLD OPEN HP CRITICAL ---
$cv = New-Canvas 760 320; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 760 320 $cCyan $bgBlue 18 36 5
Draw-Txt $g "PLAYER 2  //  BRIAN" "Consolas" 30 $true $cWhite 58 66 "Left"
Draw-Txt $g "[ CRITICAL ]" "Consolas" 26 $true $cRed 702 66 "Right"
Draw-Txt $g "HP" "Consolas" 30 $true $cMuted 58 134 "Left"
Draw-Txt $g "1 / 100" "Consolas" 34 $true $cRed 702 134 "Right"
$barBg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(160, 24, 10, 18))
$g.FillRectangle($barBg, 58, 166, 644, 34); $barBg.Dispose()
$barPen = New-Object System.Drawing.Pen($cRed, 2); $g.DrawRectangle($barPen, 58, 166, 644, 34); $barPen.Dispose()
$barFill = New-Object System.Drawing.SolidBrush($cRed); $g.FillRectangle($barFill, 62, 170, 14, 26); $barFill.Dispose()
Draw-Txt $g "STATUS : DELETION IN PROGRESS..." "Consolas" 24 $true $cCyan 380 248
$bmp.Save("$hudDir\hud_hp_critical.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 3. COLD OPEN FRIENDLY REMINDER ---
$cv = New-Canvas 1024 420; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 420 $cCyan $bgBlue 22 48 6
Draw-Txt $g "[ ! ]  SYSTEM FRIENDLY REMINDER" "Consolas" 30 $true $cCyan 512 80
Draw-Rule $g 130 894 114 ([System.Drawing.Color]::FromArgb(120, 48, 232, 255)) 2
Draw-Txt $g "THE LOSER WILL BE" "Segoe UI" 48 $true $cWhite 512 184
Draw-Txt $g "DELETED." "Impact" 102 $false $cRed 512 280
Draw-Txt $g "Have a great day!  :)" "Segoe UI" 28 $false $cMuted 512 362
$bmp.Save("$hudDir\hud_warning_deleted.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 4. CINEMA 2.5 TITLE CARD: PLAYER 2 ---
$cv = New-Canvas 1440 620; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1440 620 $cCyan ([System.Drawing.Color]::FromArgb(148, 4, 12, 28)) 26 68 6
Draw-Txt $g "E M P I R E   S T U D I O S   O R I G I N A L   S E R I E S" "Consolas" 28 $true $cGold 720 112
Draw-Rule $g 220 1220 152 ([System.Drawing.Color]::FromArgb(190, 255, 198, 46)) 2
# Subtle chromatic offset echo behind title
Draw-Txt $g "P L A Y E R  2" "Impact" 164 $false ([System.Drawing.Color]::FromArgb(140, 255, 48, 72)) 726 306
Draw-Txt $g "P L A Y E R  2" "Impact" 164 $false ([System.Drawing.Color]::FromArgb(150, 48, 232, 255)) 714 302
Draw-Txt $g "P L A Y E R  2" "Impact" 164 $false $cWhite 720 304
Draw-Rule $g 260 1180 434 ([System.Drawing.Color]::FromArgb(190, 48, 232, 255)) 2
Draw-Txt $g "EPISODE 1   //   THE WEAKEST NPC" "Consolas" 38 $true $cCyan 720 494
$bmp.Save("$hudDir\hud_title_player2.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 5. BLOCK 1: ROPE BOY VIRAL PHONE SCREEN ---
$cv = New-Canvas 600 960; $bmp=$cv[0]; $g=$cv[1]
$bgP = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 14, 16, 24))
$g.FillRectangle($bgP, 0, 0, 600, 960); $bgP.Dispose()
Draw-CinemaPanel $g 600 960 $cRed ([System.Drawing.Color]::FromArgb(200, 22, 14, 24)) 18 32 4
Draw-Txt $g "LIVE TRENDING  #1" "Consolas" 30 $true $cRed 300 72
Draw-Txt $g "ROPE BOY" "Impact" 96 $false $cWhite 300 265
Draw-Txt $g "STUCK UPSIDE DOWN" "Segoe UI" 34 $true $cGold 300 355
Draw-Txt $g "14 MINUTES!!" "Impact" 68 $false $cCyan 300 442
Draw-Rule $g 60 540 530 ([System.Drawing.Color]::FromArgb(140, 255, 255, 255)) 2
Draw-Txt $g "4,200 VIEWS" "Impact" 76 $false $cWhite 300 622
Draw-Txt $g "posted by @Kyle_LV38" "Consolas" 28 $true $cMuted 300 704
Draw-Txt $g "HAHAHA CALL A LADDER!" "Segoe UI" 26 $true $cGold 300 818
Draw-Txt $g "CLASSIC NPC MOMENT" "Segoe UI" 26 $false $cMuted 300 864
$bmp.Save("$hudDir\b1_phone_ropeboy.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 6. BLOCK 1 CLIFF: SYSTEM ACCEPT? [YES] [NO] ---
$cv = New-Canvas 1024 540; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 540 $cCyan $bgBlue 24 54 6
Draw-Txt $g "[ SYSTEM NOTIFICATION ]" "Consolas" 30 $true $cCyan 512 80
Draw-Rule $g 140 884 114 ([System.Drawing.Color]::FromArgb(130, 48, 232, 255)) 2
Draw-Txt $g "PLAYER DETECTED." "Impact" 76 $false $cWhite 512 192
Draw-Txt $g "WEAKEST IN RANGE : CONFIRMED" "Consolas" 34 $true $cGold 512 276
Draw-Txt $g "WOULD YOU LIKE TO BEGIN?" "Segoe UI" 34 $true $cMuted 512 344
# [ YES ] highlighted glowing button + [ NO ] muted button
$yesBr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(180, 24, 150, 210))
$g.FillRectangle($yesBr, 210, 396, 250, 82); $yesBr.Dispose()
$yesPen = New-Object System.Drawing.Pen($cCyan, 4); $g.DrawRectangle($yesPen, 210, 396, 250, 82); $yesPen.Dispose()
Draw-Txt $g "[ YES ]" "Consolas" 44 $true $cWhite 335 437
$noPen = New-Object System.Drawing.Pen($cMuted, 3); $g.DrawRectangle($noPen, 564, 396, 250, 82); $noPen.Dispose()
Draw-Txt $g "[ NO ]" "Consolas" 42 $true $cMuted 689 437
$bmp.Save("$hudDir\b1_accept_yesno.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 7. BLOCK 2: BRIAN LV.1 STATS WINDOW ---
$cv = New-Canvas 1024 680; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 680 $cCyan $bgBlue 24 52 6
Draw-Txt $g "PLAYER 2  //  BRIAN" "Consolas" 40 $true $cWhite 82 88 "Left"
Draw-Txt $g "LV. 1" "Impact" 54 $false $cCyan 942 88 "Right"
Draw-Rule $g 72 952 136 ([System.Drawing.Color]::FromArgb(120, 48, 232, 255)) 2
Draw-Txt $g "STR :   3          |          SPD :   4" "Consolas" 40 $true $cWhite 512 214
Draw-Txt $g "CHA :   2          |          INT :  12" "Consolas" 40 $true $cCyan 512 290
Draw-Txt $g "HUMANITY : 100%" "Consolas" 36 $true $cGreen 512 374
Draw-Rule $g 140 884 424 ([System.Drawing.Color]::FromArgb(80, 168, 196, 220)) 2
Draw-Txt $g "[ BOND : LOCKED ??? ]" "Consolas" 34 $true $cMuted 512 480
Draw-Txt $g "DAILY QUEST : 50 PUSH-UPS   //   PENALTY: ELECTRIC SHOCK" "Consolas" 26 $true $cRed 512 582
$bmp.Save("$hudDir\b2_stats_lv1.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 8. BLOCK 2: WALL PUSH-UP EXPLOIT PATCHED ZAP! ---
$cv = New-Canvas 1024 440; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 440 $cRed $bgRed 22 48 6
Draw-Txt $g "[ ANTI-CHEAT ALERT ]" "Consolas" 32 $true $cGold 512 78
Draw-Txt $g "WALL PUSH-UP DETECTED" "Impact" 76 $false $cWhite 512 184
Draw-Txt $g "NICE TRY.  EXPLOIT PATCHED." "Consolas" 38 $true $cRed 512 282
Draw-Txt $g ">>>   Z A P !   <<<" "Impact" 58 $false $cGold 512 364
$bmp.Save("$hudDir\b2_exploit_zap.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 9. BLOCK 2: LEVEL UP LV.5 +5 SPEED ---
$cv = New-Canvas 1024 500; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 500 $cCyan $bgBlue 22 48 6
Draw-Txt $g "[ QUEST COMPLETE ]" "Consolas" 32 $true $cGold 512 78
Draw-Txt $g "LEVEL UP!   LV. 1  ->  LV. 5" "Impact" 76 $false $cWhite 512 186
Draw-Txt $g "SPD :  4  ->  9   (+5 ALL POINTS)" "Consolas" 42 $true $cCyan 512 292
Draw-Txt $g "NEW SKILL UNLOCKED : [ APPRAISE ]" "Consolas" 34 $true $cGold 512 390
$bmp.Save("$hudDir\b2_levelup_lv5.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 10. BLOCK 2: APPRAISE JOSH ---
$cv = New-Canvas 920 380; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 920 380 $cCyan $bgBlue 20 42 5
Draw-Txt $g "[ APPRAISE TARGET ]" "Consolas" 28 $true $cCyan 460 72
Draw-Txt $g "JOSH   //   LV. 0  NPC" "Impact" 68 $false $cWhite 460 174
Draw-Txt $g "LOYALTY : 100%" "Consolas" 44 $true $cGold 460 282
$bmp.Save("$hudDir\b2_appraise_josh.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 11. BLOCK 2 CLIFF: APPRAISE KYLE (CRIMSON PLAYER 1!) ---
$cv = New-Canvas 1080 480; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1080 480 $cRed $bgRed 22 52 6
Draw-Txt $g "[ ! ]  APPRAISE WARNING  [ ! ]" "Consolas" 32 $true $cRed 540 78
Draw-Rule $g 130 950 112 ([System.Drawing.Color]::FromArgb(140, 255, 48, 72)) 2
Draw-Txt $g "KYLE   //   PLAYER 1" "Impact" 92 $false $cWhite 540 206
Draw-Txt $g "LEVEL 38     |     HUMANITY : 12%" "Consolas" 42 $true $cRed 540 326
Draw-Txt $g "THREAT LEVEL : EXTREME" "Consolas" 30 $true $cGold 540 404
$bmp.Save("$hudDir\b2_appraise_kyle.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 12. BLOCK 3: INTIMIDATE DEBUFF + EMERGENCY QUEST 60s ---
$cv = New-Canvas 1060 480; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1060 480 $cRed $bgRed 22 50 6
Draw-Txt $g "DEBUFF APPLIED : [ INTIMIDATE ]" "Consolas" 34 $true $cRed 530 82
Draw-Txt $g "STRENGTH  -30%" "Impact" 84 $false $cWhite 530 186
Draw-Rule $g 140 920 256 ([System.Drawing.Color]::FromArgb(150, 255, 48, 72)) 2
Draw-Txt $g "EMERGENCY QUEST : SURVIVE 60 SECONDS" "Consolas" 36 $true $cGold 530 330
Draw-Txt $g "00:60" "Consolas" 56 $true $cWhite 530 406
$bmp.Save("$hudDir\b3_emergency_60s.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 13. BLOCK 3: INT 12 COOLDOWN ANALYSIS ---
$cv = New-Canvas 960 360; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 960 360 $cCyan $bgBlue 20 42 5
Draw-Txt $g "[ INT 12  //  PATTERN DETECTED ]" "Consolas" 30 $true $cCyan 480 76
Draw-Txt $g "COOLDOWN : EVERY 3 THROWS" "Impact" 62 $false $cWhite 480 182
Draw-Txt $g "WINDOW : 1.4 SECONDS" "Consolas" 36 $true $cGold 480 278
$bmp.Save("$hudDir\b3_int12_cooldown.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 14. BLOCK 4: OVERCLOCK REWARD + FINE PRINT ---
$cv = New-Canvas 1060 520; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1060 520 $cCyan $bgBlue 22 50 6
Draw-Txt $g "[ QUEST COMPLETE  //  REWARD ]" "Consolas" 30 $true $cGold 530 76
Draw-Txt $g "SKILL : OVERCLOCK" "Impact" 92 $false $cWhite 530 184
Draw-Txt $g "3X SPEED FOR 10 SECONDS" "Consolas" 42 $true $cCyan 530 282
$accBr = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(185, 24, 150, 210))
$g.FillRectangle($accBr, 355, 336, 350, 74); $accBr.Dispose()
Draw-Txt $g "[ ACCEPT ]" "Consolas" 42 $true $cWhite 530 373
Draw-Txt $g "*fine print: steady loss of humanity per use. no refunds." "Consolas" 19 $false $cRed 530 456
$bmp.Save("$hudDir\b4_overclock_reward.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 15. BLOCK 4: LEVEL PROGRESSION (LV 12, LV 18, LV 25) + BOND +1 ---
foreach ($lv in 12,18,25) {
    $cv = New-Canvas 780 300; $bmp=$cv[0]; $g=$cv[1]
    Draw-CinemaPanel $g 780 300 $cCyan $bgBlue 18 36 5
    Draw-Txt $g "LEVEL UP!" "Consolas" 34 $true $cGold 390 76
    Draw-Txt $g ("LV. " + $lv) "Impact" 112 $false $cWhite 390 188
    $bmp.Save("$hudDir\b4_lv_$lv.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
}

$cv = New-Canvas 640 220; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 640 220 $cGold $bgGold 16 30 5
Draw-Txt $g "BOND  +1" "Impact" 82 $false $cGold 320 112
$bmp.Save("$hudDir\b4_bond_plus1.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- 16. BLOCK 4 CLIFF: HUMANITY 85% WITH CRIMSON FRACTURE CRACK! ---
$cv = New-Canvas 1024 440; $bmp=$cv[0]; $g=$cv[1]
Draw-CinemaPanel $g 1024 440 $cCyan $bgBlue 22 48 6
Draw-Txt $g "[ SYSTEM STATUS UPDATE ]" "Consolas" 30 $true $cMuted 512 82
Draw-Txt $g "HUMANITY : 85%" "Impact" 102 $false $cWhite 512 220
Draw-Txt $g "EMPATHY DAMPENER : INITIALIZING..." "Consolas" 28 $true $cRed 512 346
# Jagged crimson digital crack across top-right corner!
$cPen = New-Object System.Drawing.Pen($cRed, 5)
$g.DrawLine($cPen, 995, 32, 912, 94)
$g.DrawLine($cPen, 912, 94, 940, 148)
$g.DrawLine($cPen, 940, 148, 845, 222)
$g.DrawLine($cPen, 912, 94, 832, 118)
$g.DrawLine($cPen, 845, 222, 872, 286)
$cPen.Dispose()
$bmp.Save("$hudDir\b4_humanity_85.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# --- STITCH ONE CONTACT SHEET FOR SINGLE-IMAGE VISUAL QA ---
$picks = @(
    "hud_clock_09.png", "hud_hp_critical.png", "hud_warning_deleted.png", "hud_title_player2.png",
    "b1_phone_ropeboy.png", "b1_accept_yesno.png", "b2_stats_lv1.png", "b2_exploit_zap.png",
    "b2_levelup_lv5.png", "b2_appraise_josh.png", "b2_appraise_kyle.png", "b3_emergency_60s.png",
    "b3_int12_cooldown.png", "b4_overclock_reward.png", "b4_bond_plus1.png", "b4_humanity_85.png"
)
$tw = 420; $th = 240; $cols = 4; $rows = 4
$sh = New-Object System.Drawing.Bitmap ($tw * $cols), ($th * $rows)
$sg = [System.Drawing.Graphics]::FromImage($sh)
$sg.Clear([System.Drawing.Color]::FromArgb(255, 10, 14, 22))
for ($i = 0; $i -lt $picks.Count; $i++) {
    $fp = "$hudDir\$($picks[$i])"
    if (Test-Path $fp) {
        $im = [System.Drawing.Image]::FromFile($fp)
        $cx = ($i % $cols) * $tw; $cy = [math]::Floor($i / $cols) * $th
        $ratio = [math]::Min(($tw - 20) / $im.Width, ($th - 20) / $im.Height)
        $dw = [int]($im.Width * $ratio); $dh = [int]($im.Height * $ratio)
        $dx = $cx + [int](($tw - $dw) / 2); $dy = $cy + [int](($th - $dh) / 2)
        $sg.DrawImage($im, $dx, $dy, $dw, $dh)
        $im.Dispose()
    }
}
$sh.Save("$hudDir\hud_pack_sheet.png", [System.Drawing.Imaging.ImageFormat]::Png)
$sg.Dispose(); $sh.Dispose()
Write-Output "CINEMA 2.5 HALF 1 HUD PACK + SHEET GENERATED OK ($((Get-ChildItem $hudDir -Filter '*.png').Count) files)"
