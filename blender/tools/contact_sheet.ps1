# Hoja de contactos: junta varias imagenes en una grilla con etiqueta.
#
#   .\contact_sheet.ps1 -Out out.png -Cols 2 `
#       -Items "face.png|r01", "check\face.png|v22"
#
# Pensado para las comparativas de personaje (base anterior / base nueva).

param(
    [Parameter(Mandatory = $true)][string]$Out,
    [int]$Cols = 2,
    [int]$CellW = 760,
    [int]$Pad = 12,
    [Parameter(Mandatory = $true)][string[]]$Items
)

Add-Type -AssemblyName System.Drawing

$cells = @()
foreach ($item in $Items) {
    $parts = $item -split '\|', 2
    $path = $parts[0]
    $label = if ($parts.Count -gt 1) { $parts[1] } else { [IO.Path]::GetFileNameWithoutExtension($path) }
    if (-not (Test-Path $path)) { Write-Warning "falta $path"; continue }
    $img = [System.Drawing.Image]::FromFile((Resolve-Path $path))
    $h = [int]($img.Height * $CellW / $img.Width)
    $cells += [pscustomobject]@{ Img = $img; W = $CellW; H = $h; Label = $label }
}

if ($cells.Count -eq 0) { throw "no hay imagenes" }

$rows = [math]::Ceiling($cells.Count / $Cols)
$rowH = ($cells | Measure-Object -Property H -Maximum).Maximum
$barH = 46
$W = $Cols * $CellW + ($Cols + 1) * $Pad
$H = $rows * ($rowH + $barH) + ($rows + 1) * $Pad

$bmp = New-Object System.Drawing.Bitmap($W, $H)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(16, 14, 12))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font("Segoe UI", 20, [System.Drawing.FontStyle]::Regular)
$brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(226, 222, 214))

for ($i = 0; $i -lt $cells.Count; $i++) {
    $c = $cells[$i]
    $col = $i % $Cols
    $row = [math]::Floor($i / $Cols)
    $x = $Pad + $col * ($CellW + $Pad)
    $y = $Pad + $row * ($rowH + $barH + $Pad)
    $g.DrawImage($c.Img, $x, $y, $c.W, $c.H)
    $g.DrawString($c.Label, $font, $brush, $x + 4, ($y + $c.H + 6))
}

$g.Dispose()
$path = if ([IO.Path]::IsPathRooted($Out)) { $Out } else { Join-Path (Get-Location) $Out }
$bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Write-Output "escrito $Out ($W x $H)"
