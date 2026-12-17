Add-Type -AssemblyName System.Drawing
$dir = "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\projects\brian_bath_flood\textures"
function NewBmp($w,$h){ $b = New-Object System.Drawing.Bitmap $w,$h; $g=[System.Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'; return @($b,$g) }
function Brush($r,$g,$b){ return New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255,$r,$g,$b)) }

# Poster 1: warm sun over horizon
$p = NewBmp 600 800; $b=$p[0]; $g=$p[1]
$g.Clear([System.Drawing.Color]::FromArgb(245,236,220))
$g.FillEllipse((Brush 224 135 80), 150, 170, 300, 300)
$g.FillRectangle((Brush 41 78 120), 80, 470, 440, 14)
$g.FillRectangle((Brush 196 96 62), 80, 500, 440, 60)
$g.FillRectangle((Brush 54 90 74), 80, 575, 440, 120)
$b.Save("$dir\poster_sun.png"); $g.Dispose(); $b.Dispose()

# Poster 2: arches
$p = NewBmp 600 800; $b=$p[0]; $g=$p[1]
$g.Clear([System.Drawing.Color]::FromArgb(236,226,205))
$g.FillEllipse((Brush 207 164 74), 90, 150, 200, 400)
$g.FillEllipse((Brush 62 108 140), 250, 250, 200, 400)
$g.FillRectangle((Brush 62 108 140), 250, 450, 200, 220)
$g.FillRectangle((Brush 207 164 74), 90, 350, 200, 320)
$g.FillEllipse((Brush 187 82 60), 210, 90, 150, 150)
$b.Save("$dir\poster_arches.png"); $g.Dispose(); $b.Dispose()

# Poster 3: circles & bars
$p = NewBmp 600 800; $b=$p[0]; $g=$p[1]
$g.Clear([System.Drawing.Color]::FromArgb(240,232,214))
$g.FillEllipse((Brush 30 62 110), 140, 160, 320, 320)
$g.FillEllipse((Brush 232 168 70), 230, 250, 140, 140)
for($i=0;$i -lt 5;$i++){ $g.FillRectangle((Brush 176 84 58), 100+$i*86, 540, 56, 150-$i*18) }
$b.Save("$dir\poster_circles.png"); $g.Dispose(); $b.Dispose()

# Music notes (white with dark outline, transparent)
foreach($pair in @(@("note1",[string][char]0x266A), @("note2",[string][char]0x266B))){
  $p = NewBmp 256 256; $b=$p[0]; $g=$p[1]
  $g.Clear([System.Drawing.Color]::Transparent)
  $g.TextRenderingHint = 'AntiAliasGridFit'
  $font = New-Object System.Drawing.Font("Segoe UI Symbol", 150, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
  $path = New-Object System.Drawing.Drawing2D.GraphicsPath
  $path.AddString($pair[1], $font.FontFamily, 1, 190, (New-Object System.Drawing.PointF(30,18)), [System.Drawing.StringFormat]::GenericDefault)
  $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255,25,25,30), 9)
  $pen.LineJoin='Round'
  $g.DrawPath($pen, $path)
  $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)), $path)
  $b.Save("$dir\$($pair[0]).png"); $g.Dispose(); $b.Dispose()
}
Write-Output "textures ok"
