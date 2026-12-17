Add-Type -AssemblyName System.Drawing
$outDir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\sets\textures"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Make-Png($w, $h, $path, $drawBlock) {
    $bmp = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    & $drawBlock $g $w $h
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "[signage] $path"
}

$sfCenter = New-Object System.Drawing.StringFormat
$sfCenter.Alignment = [System.Drawing.StringAlignment]::Center
$sfCenter.LineAlignment = [System.Drawing.StringAlignment]::Center

# 1. American High School Cafeteria Menu Board
Make-Png 1600 640 "$outDir\cafe_menu_board.png" {
    param($g, $w, $h)
    $g.Clear([System.Drawing.Color]::FromArgb(255, 18, 28, 46))
    $pGold = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 248, 184, 34), 10)
    $g.DrawRectangle($pGold, 16, 16, $w - 32, $h - 32)
    $bHead = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 32, 68, 126))
    $g.FillRectangle($bHead, 26, 26, $w - 52, 130)
    $fTitle = New-Object System.Drawing.Font("Segoe UI", 56, [System.Drawing.FontStyle]::Bold)
    $fSub   = New-Object System.Drawing.Font("Segoe UI", 34, [System.Drawing.FontStyle]::Bold)
    $fItem  = New-Object System.Drawing.Font("Segoe UI", 32, [System.Drawing.FontStyle]::Regular)
    $bWhite = [System.Drawing.Brushes]::White
    $bGold  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 206, 56))
    $bCyan  = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 130, 224, 255))
    $g.DrawString("EMPIRE HIGH CAFETERIA  ·  LUNCH MENU", $fTitle, $bGold, [System.Drawing.RectangleF]::new(0, 26, $w, 130), $sfCenter)
    $cols = @(
        @("HOT LINE",   'Pepperoni Pizza .... $2.50', 'Cafeteria Spaghetti .. $2.25', 'Grilled Cheese ...... $2.00'),
        @("FRESH BAR",  'Caesar Salad ....... $2.75', 'Fresh Fruit Cup ..... $1.50', 'Crispy Apple ........ $0.75'),
        @("DRINKS",     'Cold Milk Carton ... $0.85', 'Chocolate Milk ...... $0.95', 'Orange Juice ........ $1.25')
    )
    for ($i = 0; $i -lt 3; $i++) {
        $cx = 60 + $i * 510
        $g.DrawString($cols[$i][0], $fSub, $bCyan, $cx, 190)
        $g.FillRectangle($bGold, $cx, 252, 430, 4)
        $g.DrawString($cols[$i][1], $fItem, $bWhite, $cx, 285)
        $g.DrawString($cols[$i][2], $fItem, $bWhite, $cx, 370)
        $g.DrawString($cols[$i][3], $fItem, $bWhite, $cx, 455)
    }
}

# 2. School Courtyard Marquee Sign
Make-Png 1400 520 "$outDir\school_marquee.png" {
    param($g, $w, $h)
    $g.Clear([System.Drawing.Color]::FromArgb(255, 22, 42, 78))
    $pGold = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 252, 178, 22), 14)
    $g.DrawRectangle($pGold, 18, 18, $w - 36, $h - 36)
    $fBig = New-Object System.Drawing.Font("Segoe UI", 74, [System.Drawing.FontStyle]::Bold)
    $fMid = New-Object System.Drawing.Font("Segoe UI", 42, [System.Drawing.FontStyle]::Bold)
    $bGold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 198, 42))
    $g.DrawString("EMPIRE HIGH SCHOOL", $fBig, [System.Drawing.Brushes]::White, [System.Drawing.RectangleF]::new(0, 50, $w, 170), $sfCenter)
    $bPanel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 244, 242, 232))
    $g.FillRectangle($bPanel, 80, 250, $w - 160, 190)
    $bDark = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 24, 30, 44))
    $g.DrawString("HOME OF THE TITANS  ·  DODGEBALL FINALS FRIDAY!", $fMid, $bDark, [System.Drawing.RectangleF]::new(80, 260, $w - 160, 170), $sfCenter)
}

# 3. Hallway School Banner ("GO TITANS · DODGEBALL FINALS")
Make-Png 1200 360 "$outDir\hall_banner.png" {
    param($g, $w, $h)
    $g.Clear([System.Drawing.Color]::FromArgb(255, 24, 52, 102))
    $pGold = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 252, 182, 20), 10)
    $g.DrawRectangle($pGold, 14, 14, $w - 28, $h - 28)
    $fBig = New-Object System.Drawing.Font("Segoe UI", 64, [System.Drawing.FontStyle]::Bold)
    $fSub = New-Object System.Drawing.Font("Segoe UI", 36, [System.Drawing.FontStyle]::Bold)
    $bGold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 204, 48))
    $g.DrawString("EMPIRE HIGH TITANS", $fBig, $bGold, [System.Drawing.RectangleF]::new(0, 32, $w, 150), $sfCenter)
    $g.DrawString("ANNUAL DODGEBALL TOURNAMENT · THIS FRIDAY", $fSub, [System.Drawing.Brushes]::White, [System.Drawing.RectangleF]::new(0, 195, $w, 110), $sfCenter)
}
