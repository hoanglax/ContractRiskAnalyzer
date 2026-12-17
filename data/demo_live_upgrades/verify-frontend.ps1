param(
    [string]$ArmName = 'short-1-distant',
    [string]$Edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
)

$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$Source = Join-Path $Repo '.cache/live-upgrades-src'
$Python = Join-Path $Repo '.venv/Scripts/python.exe'
$Evidence = Join-Path $PSScriptRoot $ArmName
$Id = (Get-Content -Raw (Join-Path $Evidence 'upload-response.json') | ConvertFrom-Json).body.id
$env:PYTHONPATH = Join-Path $Source 'backend'
$env:RUNS_DIR = Join-Path $Evidence 'runs'
$env:HF_HUB_OFFLINE = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PIPELINE_LLM_CONFIG = Join-Path $Source 'backend/llm.openrouter.toml'
$Port = 17423
$base = "http://127.0.0.1:$Port"
$api = Start-Process -FilePath $Python -WorkingDirectory $Source -WindowStyle Hidden -PassThru `
    -ArgumentList "-m uvicorn application.main:app --host 127.0.0.1 --port $Port" `
    -RedirectStandardOutput (Join-Path $Evidence 'ui-api-stdout.txt') `
    -RedirectStandardError (Join-Path $Evidence 'ui-api-stderr.txt')
try {
    for ($i=0; $i -lt 45; $i++) {
        try {
            $run = Invoke-RestMethod "$base/analyses/$Id" -TimeoutSec 2
            break
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if ($run.status -ne 'done' -or $run.items.Count -lt 1) { throw 'The real saved run is unavailable.' }
    $profile = Join-Path $Repo '.cache/live-upgrades-edge-profile'
    $ui = Start-Process -FilePath $Edge -WindowStyle Hidden -PassThru `
        -ArgumentList ('--headless=new --disable-gpu --disable-background-networking --no-first-run --user-data-dir="{0}" --virtual-time-budget=5000 --dump-dom "{1}"' -f $profile, "$base/demo?id=$Id") `
        -RedirectStandardOutput (Join-Path $Evidence 'ui-rendered-dom.html') `
        -RedirectStandardError (Join-Path $Evidence 'ui-browser-stderr.txt')
    if (!$ui.WaitForExit(45000)) { Stop-Process -InputObject $ui; throw 'Edge render timed out.' }
    $dom = Get-Content -Raw -Encoding UTF8 (Join-Path $Evidence 'ui-rendered-dom.html')
    $cards = [regex]::Matches($dom, '<div class="card [^"]+" id="c[0-9]+">').Count
    $shownCodes = @([regex]::Matches($dom, '<span class="pill" title="[^"]+">([AB]-[A-Z]+-[0-9, A-Z-]+)</span>') |
        ForEach-Object { $_.Groups[1].Value -split ', ' } | Sort-Object -Unique)
    $wantedCodes = @($run.items | ForEach-Object { $_.codes } | Sort-Object -Unique)
    $matched = @($wantedCodes | Where-Object { $_ -in $shownCodes })
    $loaded = $cards -eq $run.items.Count -and $matched.Count -eq $wantedCodes.Count
    [ordered]@{ url = "$base/demo?id=$Id"; analysis_id = $Id; api_status = $run.status; rendered_cards = $cards; rendered_codes = $matched; rendered_result = $loaded } |
        ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $Evidence 'ui-verification.json')
    if (!$loaded) { throw 'No rendered risk codes matched the real run.' }
}
finally {
    $api.Refresh()
    if (!$api.HasExited) { Stop-Process -InputObject $api }
}
