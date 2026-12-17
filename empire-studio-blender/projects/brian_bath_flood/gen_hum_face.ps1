Add-Type -AssemblyName System.Drawing
$dir = "C:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender\cast\faces_canonical"
function MakeHum($outName, $rx, $ry) {
  $img = [System.Drawing.Image]::FromFile("$dir\face_deadpanFlat.png")
  $bmp = New-Object System.Drawing.Bitmap 768,768
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.DrawImage($img, 0, 0, 768, 768)
  $img.Dispose()
  # erase the flat mouth line (region around x=384,y=588)
  $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
  $g.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(0,0,0,0))), 300, 560, 170, 60)
  $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
  $g.SmoothingMode = 'AntiAlias'
  $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255,45,24,18), 11)
  $g.DrawEllipse($pen, 384-$rx, 592-$ry, 2*$rx, 2*$ry)
  $g.Dispose()
  $bmp.Save("$dir\$outName.png", [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
}
MakeHum "face_hum" 14 17
MakeHum "face_hum2" 19 23
Write-Output "hum faces ok"
