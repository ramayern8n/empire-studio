# Generate crisp 2K arena graphics & robot visor HUDs for speed_robot_backflip
Add-Type -AssemblyName System.Drawing

$texDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\speed_robot_backflip\textures"
New-Item -ItemType Directory -Force -Path $texDir | Out-Null

function New-Canvas($w, $h, $bgColor) {
    $bmp = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $gfx.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    if ($null -ne $bgColor) { $gfx.Clear($bgColor) } else { $gfx.Clear([System.Drawing.Color]::Transparent) }
    return @($bmp, $gfx)
}

function Draw-CenteredText($gfx, $text, $font, $brush, $cx, $cy) {
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $gfx.DrawString($text, $font, $brush, [float]$cx, [float]$cy, $sf)
    $sf.Dispose()
}

# ------------------------------------------------------------------
# 1. Floor mint-green FRL decal (clean + cracked impact version!)
# ------------------------------------------------------------------
foreach ($mode in @("clean", "cracked")) {
    $pair = New-Canvas 1024 1024 $null
    $bmp = $pair[0]; $gfx = $pair[1]

    $mint = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(235, 118, 245, 168))
    $mintPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(190, 118, 245, 168), 10)

    # Outer octagon subtle tech ring
    $pts = @()
    for ($i = 0; $i -lt 8; $i++) {
        $ang = ($i * 45.0 + 22.5) * [math]::PI / 180.0
        $pts += [System.Drawing.PointF]::new([float](512 + 465 * [math]::Cos($ang)), [float](512 + 465 * [math]::Sin($ang)))
    }
    $gfx.DrawPolygon($mintPen, $pts)

    # Bold stylized F : R L floor letters matching hook-4.mp4
    $fBig = New-Object System.Drawing.Font("Impact", 230, [System.Drawing.FontStyle]::Bold)
    Draw-CenteredText $gfx "F : R L" $fBig $mint 512 520

    # Accent corner bars
    $gfx.FillRectangle($mint, 170, 315, 684, 16)
    $gfx.FillRectangle($mint, 170, 695, 684, 16)

    if ($mode -eq "cracked") {
        # Glowing cyan/gold radial fracture cracks from center impact!
        $rng = New-Object System.Random(77)
        $glowPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(180, 30, 230, 255), 14)
        $corePen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(245, 255, 240, 180), 5)
        $darkPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(235, 10, 12, 16), 9)
        for ($r = 0; $r -lt 16; $r++) {
            $baseA = ($r * 22.5 + ($rng.NextDouble() * 10 - 5)) * [math]::PI / 180.0
            $px = 512.0; $py = 512.0
            $lenSteps = 6
            for ($k = 1; $k -le $lenSteps; $k++) {
                $stepDist = 55.0 + $rng.NextDouble() * 32.0
                $jitter = ($rng.NextDouble() - 0.5) * 0.42
                $nx = $px + [math]::Cos($baseA + $jitter) * $stepDist
                $ny = $py + [math]::Sin($baseA + $jitter) * $stepDist
                $gfx.DrawLine($glowPen, [float]$px, [float]$py, [float]$nx, [float]$ny)
                $gfx.DrawLine($darkPen, [float]$px, [float]$py, [float]$nx, [float]$ny)
                if ($k -le 4) { $gfx.DrawLine($corePen, [float]$px, [float]$py, [float]$nx, [float]$ny) }
                $px = $nx; $py = $ny
            }
        }
        $ringPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(220, 40, 235, 255), 12)
        $gfx.DrawEllipse($ringPen, 342, 342, 340, 340)
        $glowPen.Dispose(); $corePen.Dispose(); $darkPen.Dispose(); $ringPen.Dispose()
    }

    $outPath = Join-Path $texDir ("floor_frl_" + $mode + ".png")
    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $fBig.Dispose(); $mint.Dispose(); $mintPen.Dispose(); $gfx.Dispose(); $bmp.Dispose()
}

# ------------------------------------------------------------------
# 2. Rear Giant LED Screen: FRL LIVE (S1-S4)
# ------------------------------------------------------------------
$pair = New-Canvas 1920 1080 ([System.Drawing.Color]::FromArgb(255, 8, 13, 22))
$bmp = $pair[0]; $gfx = $pair[1]

# Subtle cyber grid
$gridPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(42, 50, 220, 200), 2)
for ($gx = 0; $gx -le 1920; $gx += 96) { $gfx.DrawLine($gridPen, $gx, 0, $gx, 1080) }
for ($gy = 0; $gy -le 1080; $gy += 96) { $gfx.DrawLine($gridPen, 0, $gy, 1920, $gy) }

# Glowing mint/cyan top & bottom bars
$mintBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 92, 245, 165))
$cyanBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 35, 225, 255))
$whiteBrush = [System.Drawing.Brushes]::White
$orangeBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 255, 110, 35))

$gfx.FillRectangle($mintBrush, 0, 0, 1920, 24)
$gfx.FillRectangle($cyanBrush, 0, 1056, 1920, 24)

# Center duel glow halo
$haloBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(48, 35, 220, 255))
$gfx.FillEllipse($haloBrush, 460, 140, 1000, 760)

$fTitle = New-Object System.Drawing.Font("Impact", 190, [System.Drawing.FontStyle]::Bold)
$fSub   = New-Object System.Drawing.Font("Arial", 64, [System.Drawing.FontStyle]::Bold)
$fTag   = New-Object System.Drawing.Font("Consolas", 46, [System.Drawing.FontStyle]::Bold)

Draw-CenteredText $gfx "F : R L" $fTitle $mintBrush 960 280
Draw-CenteredText $gfx "ROBOT COMBAT ARENA" $fSub $whiteBrush 960 500
Draw-CenteredText $gfx "LIVE  //  MOTION COPY CHALLENGE" $fTag $cyanBrush 960 660

# Bottom status pill
$pillBg = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(210, 18, 32, 48))
$pillPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(255, 92, 245, 165), 6)
$gfx.FillRectangle($pillBg, 460, 790, 1000, 120)
$gfx.DrawRectangle($pillPen, 460, 790, 1000, 120)
Draw-CenteredText $gfx "SYNC MODE: ACTIVE  [100%]" $fTag $orangeBrush 960 850

$bmp.Save((Join-Path $texDir "screen_frl_live.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$gridPen.Dispose(); $mintBrush.Dispose(); $cyanBrush.Dispose(); $orangeBrush.Dispose(); $haloBrush.Dispose(); $pillBg.Dispose(); $pillPen.Dispose()
$fTitle.Dispose(); $fSub.Dispose(); $fTag.Dispose(); $gfx.Dispose(); $bmp.Dispose()

# ------------------------------------------------------------------
# 3. Rear Giant LED Screen Punchline: NEW KING: BOT #7 (S5-S7)
# ------------------------------------------------------------------
$pair = New-Canvas 1920 1080 ([System.Drawing.Color]::FromArgb(255, 14, 10, 28))
$bmp = $pair[0]; $gfx = $pair[1]

# Radiant sunburst rays
$rayBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(40, 255, 200, 35))
for ($k = 0; $k -lt 16; $k++) {
    $a1 = ($k * 22.5) * [math]::PI / 180.0
    $a2 = ($k * 22.5 + 9.0) * [math]::PI / 180.0
    $poly = @(
        [System.Drawing.PointF]::new(960, 540),
        [System.Drawing.PointF]::new([float](960 + 1300 * [math]::Cos($a1)), [float](540 + 1300 * [math]::Sin($a1))),
        [System.Drawing.PointF]::new([float](960 + 1300 * [math]::Cos($a2)), [float](540 + 1300 * [math]::Sin($a2)))
    )
    $gfx.FillPolygon($rayBrush, $poly)
}

$goldBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 255, 210, 45))
$cyanBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 45, 238, 255))
$redBrush  = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(255, 255, 65, 85))
$whiteBrush = [System.Drawing.Brushes]::White

# Border frame
$borderPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(255, 255, 210, 45), 22)
$gfx.DrawRectangle($borderPen, 28, 28, 1864, 1024)

# Draw stylized golden crown at top center
$crownPts = @(
    [System.Drawing.PointF]::new(790, 255),
    [System.Drawing.PointF]::new(765, 120),
    [System.Drawing.PointF]::new(875, 190),
    [System.Drawing.PointF]::new(960, 85),
    [System.Drawing.PointF]::new(1045, 190),
    [System.Drawing.PointF]::new(1155, 120),
    [System.Drawing.PointF]::new(1130, 255)
)
$gfx.FillPolygon($goldBrush, $crownPts)

$fKing = New-Object System.Drawing.Font("Impact", 110, [System.Drawing.FontStyle]::Bold)
$fBot  = New-Object System.Drawing.Font("Impact", 250, [System.Drawing.FontStyle]::Bold)
$fSub2 = New-Object System.Drawing.Font("Consolas", 56, [System.Drawing.FontStyle]::Bold)

Draw-CenteredText $gfx "NEW KING!" $fKing $goldBrush 960 355
Draw-CenteredText $gfx "BOT #7" $fBot $cyanBrush 960 615
Draw-CenteredText $gfx "999% OVERDRIVE  //  SIUUUU!" $fSub2 $whiteBrush 960 880

# Confetti sparks
$rng = New-Object System.Random(107)
for ($c = 0; $c -lt 90; $c++) {
    $cx = $rng.Next(60, 1860); $cy = $rng.Next(60, 1020)
    $cw = $rng.Next(12, 34); $ch = $rng.Next(8, 20)
    $cb = @($goldBrush, $cyanBrush, $redBrush)[$c % 3]
    $gfx.FillRectangle($cb, $cx, $cy, $cw, $ch)
}

$bmp.Save((Join-Path $texDir "screen_bot7_king.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$rayBrush.Dispose(); $goldBrush.Dispose(); $cyanBrush.Dispose(); $redBrush.Dispose(); $borderPen.Dispose()
$fKing.Dispose(); $fBot.Dispose(); $fSub2.Dispose(); $gfx.Dispose(); $bmp.Dispose()

# ------------------------------------------------------------------
# 4. Side Banner: ENERGY SUPPLY (matching hook-4.mp4 top right!)
# ------------------------------------------------------------------
$pair = New-Canvas 1024 256 ([System.Drawing.Color]::FromArgb(255, 12, 16, 22))
$bmp = $pair[0]; $gfx = $pair[1]
$cyanPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(255, 120, 245, 220), 8)
$gfx.DrawRectangle($cyanPen, 10, 10, 1004, 236)
$fBanner = New-Object System.Drawing.Font("Impact", 92, [System.Drawing.FontStyle]::Bold)
Draw-CenteredText $gfx "ENERGY SUPPLY" $fBanner ([System.Drawing.Brushes]::White) 512 132
$bmp.Save((Join-Path $texDir "banner_energy_supply.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$cyanPen.Dispose(); $fBanner.Dispose(); $gfx.Dispose(); $bmp.Dispose()

# ------------------------------------------------------------------
# 5. Robot Visor HUDs (512x256, crisp glowing text for close-up!)
# ------------------------------------------------------------------
$visorSpecs = @(
    @{ name="visor_idle";      bg=@(4,10,16);  col=@(30,235,255);  line1="OPTIC SYNC";  line2="[ READY ]" },
    @{ name="visor_copying";   bg=@(4,14,24);  col=@(60,255,220);  line1="COPYING...";  line2="LOCK ON: #7" },
    @{ name="visor_overdrive"; bg=@(28,4,8);   col=@(255,45,60);   line1="999%";        line2="OVERDRIVE!" },
    @{ name="visor_bot7";      bg=@(10,12,26); col=@(255,215,45);  line1="BOT #7";      line2="SIUUUU!" }
)
foreach ($spSpec in $visorSpecs) {
    $bgc = [System.Drawing.Color]::FromArgb(255, $spSpec.bg[0], $spSpec.bg[1], $spSpec.bg[2])
    $fgc = [System.Drawing.Color]::FromArgb(255, $spSpec.col[0], $spSpec.col[1], $spSpec.col[2])
    $pair = New-Canvas 512 256 $bgc
    $bmp = $pair[0]; $gfx = $pair[1]

    $br = [System.Drawing.SolidBrush]::new($fgc)
    $pn = [System.Drawing.Pen]::new($fgc, 6)
    $scanPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(55, $spSpec.col[0], $spSpec.col[1], $spSpec.col[2]), 2)
    for ($sy = 8; $sy -lt 256; $sy += 12) { $gfx.DrawLine($scanPen, 0, $sy, 512, $sy) }

    # Corner HUD brackets
    $gfx.DrawLines($pn, @([System.Drawing.Point]::new(16,56), [System.Drawing.Point]::new(16,16), [System.Drawing.Point]::new(64,16)))
    $gfx.DrawLines($pn, @([System.Drawing.Point]::new(448,16), [System.Drawing.Point]::new(496,16), [System.Drawing.Point]::new(496,56)))
    $gfx.DrawLines($pn, @([System.Drawing.Point]::new(16,200), [System.Drawing.Point]::new(16,240), [System.Drawing.Point]::new(64,240)))
    $gfx.DrawLines($pn, @([System.Drawing.Point]::new(448,240), [System.Drawing.Point]::new(496,240), [System.Drawing.Point]::new(496,200)))

    $fV1 = New-Object System.Drawing.Font("Impact", 72, [System.Drawing.FontStyle]::Bold)
    $fV2 = New-Object System.Drawing.Font("Consolas", 42, [System.Drawing.FontStyle]::Bold)
    Draw-CenteredText $gfx $spSpec.line1 $fV1 $br 256 96
    Draw-CenteredText $gfx $spSpec.line2 $fV2 ([System.Drawing.Brushes]::White) 256 186

    $bmp.Save((Join-Path $texDir ($spSpec.name + ".png")), [System.Drawing.Imaging.ImageFormat]::Png)
    $br.Dispose(); $pn.Dispose(); $scanPen.Dispose(); $fV1.Dispose(); $fV2.Dispose(); $gfx.Dispose(); $bmp.Dispose()
}

Write-Host "ALL TEXTURES GENERATED IN $texDir"
Get-ChildItem $texDir -Filter "*.png" | Select-Object Name, Length
