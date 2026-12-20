# Average brightness (0-255, mean of R,G,B over a 4-pixel grid) of each screenshot matching a prefix, grouped by name without the last _<n>
# (the lowest of a group is kept, to skip lightning). Usage: mean.ps1 <prefix>
param([string]$Prefix)
Add-Type -AssemblyName System.Drawing
$dir = 'D:\UnrealProjects\CastleNews\CastleNews\Saved\Screenshots\WindowsEditor'
$res = @{}
Get-ChildItem $dir -Filter "$Prefix*.png" | ForEach-Object {
    $b = [System.Drawing.Bitmap]::FromFile($_.FullName); $s = 0; $n = 0
    for ($y = 0; $y -lt $b.Height; $y += 4) { for ($x = 0; $x -lt $b.Width; $x += 4) { $p = $b.GetPixel($x, $y); $s += ($p.R + $p.G + $p.B) / 3; $n++ } }
    $b.Dispose(); $k = $_.BaseName -replace '_\d+$', ''; $m = $s / $n
    if (-not $res.ContainsKey($k) -or $m -lt $res[$k]) { $res[$k] = $m }
}
$res.GetEnumerator() | Sort-Object Name | ForEach-Object { '{0,-20} {1,6:N2}' -f $_.Name, $_.Value }
