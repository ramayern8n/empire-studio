Add-Type -AssemblyName System.Drawing
$dir = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\renders\player2_preview"
$items = @(
    @("set_01_hallway.png",      "1. American High School Hallway (Sculta Props + Cast)"),
    @("set_01b_cafeteria.png",   "2. Grand Sunlit Cafeteria Commons (Menu + Vending + Cast)"),
    @("set_02_courtyard.png",    "3. School Courtyard, Marquee & Sculta Bikes (3D Trees)"),
    @("set_03_nana_kitchen.png", "4. Cozy Sunlit Nana's Kitchen (Sculta Stove + 1985 Trophy)"),
    @("set_04_kyle_mansion.png", "5. Kyle's Mansion (Sculta Chandeliers + 3-Tier Cake)"),
    @("set_05_boss_trial.png",   "6. Antivirus Boss: THE TRIAL (Sculta Sculpted Mecha!)")
)
$tw = 960; $th = 540; $cols = 3; $rows = 2
$bmp = New-Object System.Drawing.Bitmap(($tw * $cols), ($th * $rows))
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$fnt = New-Object System.Drawing.Font("Segoe UI", 22, [System.Drawing.FontStyle]::Bold)
$bg = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(210, 14, 22, 36))
$gold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 198, 48))
for ($i = 0; $i -lt $items.Count; $i++) {
    $p = Join-Path $dir $items[$i][0]
    if (-not (Test-Path $p)) { continue }
    $img = [System.Drawing.Image]::FromFile($p)
    $x = ($i % $cols) * $tw; $y = [int][math]::Floor($i / $cols) * $th
    $g.DrawImage($img, $x, $y, $tw, $th)
    $g.FillRectangle($bg, $x + 12, $y + 12, 820, 44)
    $g.DrawString($items[$i][1], $fnt, $gold, $x + 22, $y + 18)
    $img.Dispose()
}
$out = Join-Path $dir "player2_sets_sheet_v2.png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "[SAVED] $out"
