$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath '.env' -PathType Leaf)) {
        throw 'Copy .env.example to .env. Set OPENROUTER_API_KEY locally to enable contract analysis.'
    }

    docker compose up --build --wait
    if ($LASTEXITCODE -ne 0) {
        throw "Compose startup failed (exit $LASTEXITCODE). Check Docker Desktop and docker compose logs --tail 100 backend."
    }

    $binding = docker compose port backend 8000
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not resolve the published React application URL.'
    }
    Write-Host "Application http://$binding/"
}
finally {
    Pop-Location
}
