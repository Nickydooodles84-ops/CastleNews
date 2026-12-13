# Contact sheet: sheet.ps1 <glob prefix> <out.png> [columns]. Reads Saved/Screenshots/WindowsEditor.
param($Prefix,$Out,[int]$Cols=3)
Add-Type -AssemblyName System.Drawing
$f=Get-ChildItem "D:\UnrealProjects\CastleNews\CastleNews\Saved\Screenshots\WindowsEditor\$Prefix*.png" | Sort-Object LastWriteTime
$W=640;$H=360;$rows=[math]::Ceiling($f.Count/$Cols)
$b=New-Object Drawing.Bitmap ($W*$Cols),($H*$rows); $g=[Drawing.Graphics]::FromImage($b); $ft=New-Object Drawing.Font 'Arial',14; $i=0
foreach($x in $f){$im=[Drawing.Image]::FromFile($x.FullName);$px=($i%$Cols)*$W;$py=[math]::Floor($i/$Cols)*$H;$g.DrawImage($im,$px,$py,$W,$H);$g.DrawString($x.BaseName,$ft,[Drawing.Brushes]::Yellow,$px+6,$py+6);$im.Dispose();$i++}
$b.Save($Out);$g.Dispose();$b.Dispose();"$i images"
