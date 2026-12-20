# cap.ps1 <tool-result txt> <name>: decode a CaptureViewport/CaptureEditorImage result into Saved/Screenshots/chapel20/<name>.png (and a 1280-wide jpg)
param($src, $name)
Add-Type -AssemblyName System.Drawing
$out = 'D:\UnrealProjects\CastleNews\CastleNews\Saved\Screenshots\chapel20'; New-Item -ItemType Directory -Force $out | Out-Null
$j = Get-Content $src -Raw | ConvertFrom-Json
$d = if ($j.returnValue.image) { $j.returnValue.image.data } else { $j.returnValue.data }
[IO.File]::WriteAllBytes("$out\$name.png", [Convert]::FromBase64String($d))
$img = [Drawing.Image]::FromFile("$out\$name.png"); $w = 1280; $h = [int]($img.Height * $w / $img.Width)
$bmp = New-Object Drawing.Bitmap $w, $h; $g = [Drawing.Graphics]::FromImage($bmp); $g.InterpolationMode = 'HighQualityBicubic'; $g.DrawImage($img, 0, 0, $w, $h)
$bmp.Save("$out\$name.jpg", [Drawing.Imaging.ImageFormat]::Jpeg); $g.Dispose(); $bmp.Dispose(); $img.Dispose()
"$out\$name.jpg"
