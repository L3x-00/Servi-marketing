param(
    [string]$Root = "D:\servi-marketing"
)

$ErrorActionPreference = "Stop"

$directories = @(
    "$Root\config",
    "$Root\docs",
    "$Root\templates\campaign",
    "$Root\templates\provider",
    "$Root\campaigns",
    "$Root\scripts",
    "$Root\.agents\skills\servi-creative-production",
    "$Root\storage\assets\brand\logos",
    "$Root\storage\assets\brand\icons",
    "$Root\storage\assets\brand\documents",
    "$Root\storage\assets\app\screenshots",
    "$Root\storage\assets\providers\photos",
    "$Root\storage\assets\providers\videos",
    "$Root\storage\assets\narrative",
    "$Root\storage\generations\chatgpt-images",
    "$Root\storage\generations\higgsfield",
    "$Root\storage\canva",
    "$Root\storage\exports",
    "$Root\storage\archive",
    "$Root\temp"
)

foreach ($dir in $directories) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}

Write-Host "Estructura creada en $Root" -ForegroundColor Green
Write-Host "Siguiente paso:" -ForegroundColor Cyan
Write-Host "1. Copia logos oficiales a storage\assets\brand\logos"
Write-Host "2. Copia capturas reales a storage\assets\app\screenshots"
Write-Host "3. Copia fotos autorizadas a storage\assets\providers\photos"
Write-Host "4. Ejecuta scripts\verify.ps1"
