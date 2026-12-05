param(
    [Parameter(Mandatory=$true)][string]$Type,
    [Parameter(Mandatory=$true)][string]$Slug,
    [string]$Root = "D:\servi-marketing"
)

$ErrorActionPreference = "Stop"
$date = Get-Date -Format "yyyy-MM-dd"
$name = "${date}_${Type}_${Slug}"
$target = Join-Path $Root "campaigns\$name"
$template = Join-Path $Root "templates\campaign"

if (Test-Path $target) {
    throw "La campaña ya existe: $target"
}

New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item "$template\*" $target -Recurse -Force

$campaignFile = Join-Path $target "campaign.yaml"
(Get-Content $campaignFile -Raw).
    Replace("YYYY-MM-DD_tipo_slug", $name).
    Replace("created_at:", "created_at: $(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss')").
    Replace("updated_at:", "updated_at: $(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss')") |
    Set-Content $campaignFile -Encoding UTF8

Write-Host "Campania creada: $target" -ForegroundColor Green
