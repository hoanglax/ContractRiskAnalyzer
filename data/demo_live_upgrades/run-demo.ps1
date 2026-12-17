param(
    [Parameter(Mandatory=$true)][ValidateSet('0','1')][string]$ShortTerm,
    [string]$Source = 'D:/ContractRiskAnalyzer/.cache/live-upgrades-src',
    [string]$Tag = '',
    [string]$Contract = (Join-Path $PSScriptRoot 'contract.txt')
)

$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$Python = Join-Path $Repo '.venv/Scripts/python.exe'
$Port = 17421 + [int]$ShortTerm
$Arm = Join-Path $PSScriptRoot "short-$ShortTerm$Tag"
New-Item -ItemType Directory -Path $Arm -ErrorAction Stop | Out-Null
$env:PYTHONPATH = Join-Path $Source 'backend'
$env:PIPELINE_LLM_CONFIG = Join-Path $Source 'backend/llm.openrouter.toml'
$env:DEMO_OPENROUTER_ENV = Join-Path $Repo '.env'
$env:RUNS_DIR = Join-Path $Arm 'runs'
$env:EXPLANATION_CONTEXT_PACKET = '1'
$env:EXPLANATION_SHORT_TERM_CONTEXT = $ShortTerm
$env:EXPLANATION_SHORT_TERM_CONTRACT_BYTES = '4096'
$env:EXPLANATION_CONTEXT_WINDOW = '18000'
$env:DETECTION_MODE = 'group'
$env:KB_TOKENIZER = 'pairs'
$env:HF_HUB_OFFLINE = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$process = Start-Process -FilePath $Python -WorkingDirectory $Source -WindowStyle Hidden -PassThru `
    -ArgumentList ('"{0}" --port {1} --events "{2}"' -f (Join-Path $PSScriptRoot 'serve_observed.py'), $Port, (Join-Path $Arm 'events.jsonl')) `
    -RedirectStandardOutput (Join-Path $Arm 'server-stdout.txt') `
    -RedirectStandardError (Join-Path $Arm 'server-stderr.txt')
try {
    & $Python (Join-Path $PSScriptRoot 'upload.py') "http://127.0.0.1:$Port" $Arm --contract $Contract
    if ($LASTEXITCODE -ne 0) { throw "Upload or poll failed with exit $LASTEXITCODE" }
}
finally {
    $process.Refresh()
    if (!$process.HasExited) { Stop-Process -InputObject $process }
}
