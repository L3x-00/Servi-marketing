param(
    [string]$Root = "D:\servi-marketing"
)

$ErrorActionPreference = "Stop"
Set-Location $Root

if (-not (Test-Path ".git")) {
    git init
}

git add README.md AGENTS.md .gitignore .env.example config docs templates scripts .agents
git commit -m "chore: inicializar sistema de marketing de Servi"

Write-Host "Repositorio Git inicializado." -ForegroundColor Green
