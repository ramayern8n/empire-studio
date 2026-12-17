Add-Type -AssemblyName System.Drawing

$proj = "c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\player2_ep1"

function Make-Sheet {
    param(
        [string]$OutName,
        [string]$Title,
        [array]$Blocks,
        [int]$Cols = 4,
        [int]$TileW = 640,
        [int]$TileH = 360
    )
    $items = @()
    foreach ($b in $Blocks) {
        $dir = Join-Path $proj "$($b)_board"
        if (Test-Path $dir) {
            $files = Get-ChildItem -Path $dir -Filter "$($b)_f*.png" | Sort-Object Name
            foreach ($f in $files) {
                $items += [PSCustomObject]@{
                    Label = "$($b.ToUpper()) | $($f.BaseName)"
                    Path  = $f.FullName
                }
            }
        }
    }
    if ($items.Count -eq 0) {
        Write-Host "SKIP $OutName (no files)"
        return
    }

    $rows = [Math]::Ceiling($items.Count / $Cols)
    $headerH = 56
    $pad = 12
    $labelH = 30
    $W = $Cols * ($TileW + $pad) + $pad
    $H = $headerH + $rows * ($TileH + $labelH + $pad) + $pad

    $bmp = New-Object System.Drawing.Bitmap($W, $H)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

    $g.Clear([System.Drawing.Color]::FromArgb(14, 16, 22))
    $hdrBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(22, 26, 38))
    $g.FillRectangle($hdrBrush, 0, 0, $W, $headerH)

    $fontTitle = New-Object System.Drawing.Font("Segoe UI", 20, [System.Drawing.FontStyle]::Bold)
    $fontLbl   = New-Object System.Drawing.Font("Segoe UI", 13, [System.Drawing.FontStyle]::Bold)
    $cyanBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(100, 235, 255))
    $lblBg     = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(24, 28, 40))
    $whiteBrush= New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(238, 244, 255))

    $g.DrawString($Title, $fontTitle, $cyanBrush, 18, 12)

    for ($i = 0; $i -lt $items.Count; $i++) {
        $r = [Math]::Floor($i / $Cols)
        $c = $i % $Cols
        $x = $pad + $c * ($TileW + $pad)
        $y = $headerH + $pad + $r * ($TileH + $labelH + $pad)

        $img = [System.Drawing.Image]::FromFile($items[$i].Path)
        $g.DrawImage($img, $x, $y, $TileW, $TileH)
        $img.Dispose()

        $g.FillRectangle($lblBg, $x, $y + $TileH, $TileW, $labelH)
        $g.DrawString($items[$i].Label, $fontLbl, $whiteBrush, $x + 10, $y + $TileH + 4)
    }

    $outPath = Join-Path $proj $OutName
    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "SAVED $OutName ($($items.Count) tiles, ${W}x${H})"
}

Make-Sheet -OutName "ep1_review_sheet_b1_b2.png" -Title "EPISODE 1 REVIEW (1/4) - BLOCK 1: ROPE BOY + BLOCK 2: THE EXPLOIT" -Blocks @("b1", "b2")
Make-Sheet -OutName "ep1_review_sheet_b3_b4.png" -Title "EPISODE 1 REVIEW (2/4) - BLOCK 3: LEVEL 33 + BLOCK 4: FINE PRINT" -Blocks @("b3", "b4")
Make-Sheet -OutName "ep1_review_sheet_b5_b7.png" -Title "EPISODE 1 REVIEW (3/4) - BLOCK 5: PAYBACK + BLOCK 6: SAME QUEST + BLOCK 7: ZERO PERCENT" -Blocks @("b5", "b6", "b7")
Make-Sheet -OutName "ep1_review_sheet_b8_b9.png" -Title "EPISODE 1 REVIEW (4/4) - BLOCK 8: DIVIDE BY ZERO (CLIMAX) + BLOCK 9: PLAYER ZERO" -Blocks @("b8", "b9")
