Add-Type -AssemblyName System.Drawing

$outDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1\hud"
if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }

function Draw-CinemaHud {
    param(
        [string]$FileName,
        [int]$W, [int]$H,
        [string]$Header,
        [string]$Title,
        [string]$Sub1 = "",
        [string]$Sub2 = "",
        [string]$Accent = "#26ecff",
        [string]$BgTint = "#061422",
        [bool]$Cracked = $false,
        [bool]$Retro8Bit = $false
    )
    $bmp = New-Object System.Drawing.Bitmap $W, $H
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.Clear([System.Drawing.Color]::Transparent)

    $accCol = [System.Drawing.ColorTranslator]::FromHtml($Accent)
    $bgRaw = [System.Drawing.ColorTranslator]::FromHtml($BgTint)
    $bgFill = [System.Drawing.Color]::FromArgb(205, $bgRaw.R, $bgRaw.G, $bgRaw.B)
    $borderThin = [System.Drawing.Color]::FromArgb(140, $accCol.R, $accCol.G, $accCol.B)
    $glowCol = [System.Drawing.Color]::FromArgb(80, $accCol.R, $accCol.G, $accCol.B)

    $pad = 22
    $rect = New-Object System.Drawing.Rectangle $pad, $pad, ($W - 2*$pad), ($H - 2*$pad)
    $bFill = New-Object System.Drawing.SolidBrush $bgFill
    $g.FillRectangle($bFill, $rect)

    # Subtle scanlines
    $scanPen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(22, $accCol.R, $accCol.G, $accCol.B)), 1
    for ($y = $pad + 6; $y -lt ($H - $pad); $y += 8) {
        $g.DrawLine($scanPen, $pad, $y, ($W - $pad), $y)
    }

    # Outer thin border + bold Cinema 2.5 [ ] corner brackets
    $pThin = New-Object System.Drawing.Pen $borderThin, 2
    $g.DrawRectangle($pThin, $rect)
    $pBrk = New-Object System.Drawing.Pen $accCol, 6
    $pGlow = New-Object System.Drawing.Pen $glowCol, 14
    $blen = 42
    foreach ($pen in @($pGlow, $pBrk)) {
        # TL
        $g.DrawLine($pen, $pad, $pad, $pad + $blen, $pad); $g.DrawLine($pen, $pad, $pad, $pad, $pad + $blen)
        # TR
        $g.DrawLine($pen, $W-$pad, $pad, $W-$pad-$blen, $pad); $g.DrawLine($pen, $W-$pad, $pad, $W-$pad, $pad+$blen)
        # BL
        $g.DrawLine($pen, $pad, $H-$pad, $pad+$blen, $H-$pad); $g.DrawLine($pen, $pad, $H-$pad, $pad, $H-$pad-$blen)
        # BR
        $g.DrawLine($pen, $W-$pad, $H-$pad, $W-$pad-$blen, $H-$pad); $g.DrawLine($pen, $W-$pad, $H-$pad, $W-$pad, $H-$pad-$blen)
    }

    if ($Cracked) {
        $pCrk = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(230, 255, 42, 62)), 4
        $g.DrawLine($pCrk, $W-$pad-16, $pad+18, $W-$pad-130, $pad+95)
        $g.DrawLine($pCrk, $W-$pad-130, $pad+95, $W-$pad-88, $pad+180)
        $g.DrawLine($pCrk, $W-$pad-130, $pad+95, $W-$pad-210, $pad+125)
    }

    $ff = if ($Retro8Bit) { "Consolas" } else { "Segoe UI" }
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center

    $fHdr = New-Object System.Drawing.Font($ff, 22, [System.Drawing.FontStyle]::Bold)
    $fTit = New-Object System.Drawing.Font($ff, $(if ($Title.Length -gt 24) { 40 } else { 54 }), [System.Drawing.FontStyle]::Bold)
    $fSub = New-Object System.Drawing.Font($ff, 24, [System.Drawing.FontStyle]::Bold)
    $fSub2 = New-Object System.Drawing.Font($ff, 20, [System.Drawing.FontStyle]::Regular)

    $bAcc = New-Object System.Drawing.SolidBrush $accCol
    $bWht = [System.Drawing.Brushes]::White
    $bSoft = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(225, 220, 238, 250))

    $g.DrawString($Header, $fHdr, $bAcc, (New-Object System.Drawing.RectangleF 40, ($pad + 26), ($W - 80), 42), $sf)
    $g.DrawString($Title, $fTit, $bWht, (New-Object System.Drawing.RectangleF 40, ($H * 0.34), ($W - 80), 86), $sf)
    if ($Sub1) {
        $g.DrawString($Sub1, $fSub, $bAcc, (New-Object System.Drawing.RectangleF 40, ($H * 0.62), ($W - 80), 48), $sf)
    }
    if ($Sub2) {
        $g.DrawString($Sub2, $fSub2, $bSoft, (New-Object System.Drawing.RectangleF 40, ($H * 0.76), ($W - 80), 40), $sf)
    }

    $bmp.Save((Join-Path $outDir $FileName), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}

Draw-CinemaHud "b5_post_clip.png"       960 440 "[ BONUS QUEST ]" "POST THE CLIP?" "REWARD : +1,000 XP" "[  POST NOW  ]" "#26ecff" "#061626"
Draw-CinemaHud "b6_views_40k.png"       880 420 "[ TRENDING #1 ]" "40,000 VIEWS" "KYLE FALLS IN SPAGHETTI" "LIVE SHARES +940%" "#ffbe26" "#1a1206"
Draw-CinemaHud "b6_humanity_31.png"     960 440 "[ SYSTEM STATUS ]" "HUMANITY : 31%" "GREAT PROGRESS!" "EMPATHY DAMPENER : ACTIVE" "#ff3b52" "#1e0810" $true
Draw-CinemaHud "b6_tablet_dad.png"      880 540 "INCOMING NOTIFICATION" "DAD : CALL MISSED" "LOCATION : MILAN" "WIRE TRANSFER : +$500.00  //  HAPPY BIRTHDAY" "#ff6a6a" "#10141c"
Draw-CinemaHud "b6_final_quest.png"    1040 480 "[ ! ] LEVELS MATCHED : LV.38 vs LV.38" "FINAL QUEST UNLOCKED" "FRIDAY 3:00 PM // SCHOOL GYM" "WINNER STAYS  |  LOSER DELETED" "#ff263c" "#22060a" $true
Draw-CinemaHud "b7_cold_mode_0.png"     980 450 "[ SYSTEM MILESTONE ]" "HUMANITY : 0%" "COLD MODE UNLOCKED" "ALL DISTRACTIONS REMOVED" "#24d8ff" "#040d18" $true
Draw-CinemaHud "b7_bond_online.png"     860 360 "[ BOND TAB ]" "JOSH  (ONLINE)" "LOYALTY : 100%" "[ TAP TO DISMISS ]" "#ffd23c" "#1a1406"
Draw-CinemaHud "b8_party_invite.png"    980 460 "[ BOND OVERRIDE ]" "INVITE TO PARTY : KYLE" "SAME TEAM = NO LOSER" "[  ACCEPT  ]" "#ffd23c" "#0b1a2a"
Draw-CinemaHud "b8_divide_by_zero.png" 1060 490 "[ CRITICAL SYSTEM ERROR ]" "DIVIDE BY ZERO" "STEALTH MODE : OFFLINE" "SPAWNING ANTIVIRUS : THE TRIAL" "#ff1c32" "#240408" $true
Draw-CinemaHud "b8_zero_dmg.png"        760 320 "[ PREDICTED ATTACK ]" "0 DMG" "LEVEL 38 BLOCKED" "" "#ff3044" "#20060a"
Draw-CinemaHud "b8_crit_tuna.png"       980 420 "[ ERROR : CANNOT CALCULATE ]" "TUNA SANDWICH!" "CRITICAL HIT : 9,999 DMG" "" "#ffd82e" "#241804"
Draw-CinemaHud "b8_best_friends.png"   1060 480 "[ UNAUTHORIZED CO-OP SKILL ]" "BEST FRIENDS" "BRIAN + KYLE  //  CHARGE 100%" ">>>  FIRE  <<<" "#ffdd38" "#1c1404"
Draw-CinemaHud "b9_humanity_rising.png" 940 420 "[ SYSTEM UPDATE ]" "HUMANITY : 1%" "AND RISING..." "COLD MODE : DISABLED" "#4cf2ff" "#071a26"
Draw-CinemaHud "b9_player_zero_8bit.png" 980 460 "> VINTAGE OS // 1985" "PLAYER ZERO DETECTED" "WELCOME BACK, NANA." "SCHOOLWIDE ROLLOUT : 48 HOURS" "#38ff68" "#041608" $false $true
Draw-CinemaHud "b9_season2_cliff.png"  1080 480 "> NEXT TRANSMISSION" "SEASON 2" "EVERYONE GETS A SYSTEM" "PLAYER 2 WILL RETURN" "#38ff68" "#041408" $false $true

Write-Host "[HALF2_HUDS_OK] 15 Cinema 2.5 Half 2 HUD PNGs generated!"
