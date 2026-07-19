param(
    [string]$Root = "D:\servi-marketing"
)

$ErrorActionPreference = "Stop"
$errors = @()

$required = @(
    "README.md",
    "AGENTS.md",
    "config\project.json",
    "docs\MARCA_SERVI.md",
    "docs\POLITICA_REALIDAD_IA.md",
    "docs\FUNCIONES_PUBLICITABLES.md",
    "docs\FLUJO_PRODUCCION.md",
    "templates\campaign\campaign.yaml",
    "templates\campaign\brief.md",
    "templates\campaign\facts.md",
    "templates\campaign\assets.csv",
    "templates\campaign\generation-log.csv"
)

foreach ($item in $required) {
    $path = Join-Path $Root $item
    if (-not (Test-Path $path)) {
        $errors += "Falta: $item"
    }
}

try {
    $version = & higgsfield --version 2>$null
    Write-Host "Higgsfield: $version" -ForegroundColor Green
}
catch {
    $errors += "Higgsfield CLI no está disponible en PATH."
}

if ($errors.Count -gt 0) {
    Write-Host "Verificación con errores:" -ForegroundColor Red
    $errors | ForEach-Object { Write-Host "- $_" -ForegroundColor Red }
    exit 1
}

Write-Host "Estructura válida." -ForegroundColor Green
Write-Host "Nota: la autenticación se valida al ejecutar una operación de Higgsfield." -ForegroundColor Yellow
