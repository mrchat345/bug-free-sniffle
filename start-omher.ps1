[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$dataRoot = Join-Path $PSScriptRoot '.prototype'
$app = Join-Path $env:LOCALAPPDATA 'omher\omher.exe'
if (-not (Test-Path -LiteralPath $app)) { throw 'Run install-omher.ps1 first.' }
if (-not (Test-Path -LiteralPath (Join-Path $dataRoot 'profiles\workstation\config.yaml'))) { throw 'The workstation Hermes/OMH profile is missing.' }
$hermes = (Get-Command hermes -ErrorAction Stop).Source
$installRoot = Split-Path (Split-Path $hermes -Parent) -Parent
$bridgePython = $null
foreach ($root in @($dataRoot, $installRoot, (Join-Path $env:LOCALAPPDATA 'hermes')) | Select-Object -Unique) {
    foreach ($installation in @(Get-ChildItem (Join-Path $root 'installs') -Directory -ErrorAction SilentlyContinue)) {
        $factsFile = Join-Path $installation.FullName 'facts.json'
        if (-not (Test-Path -LiteralPath $factsFile)) { continue }
        $facts = Get-Content -LiteralPath $factsFile -Raw | ConvertFrom-Json
        if (-not $facts.packages.venv.environment) { continue }
        $candidate = Join-Path $facts.packages.venv.environment 'Scripts\python.exe'
        if (-not (Test-Path -LiteralPath $candidate)) { continue }
        & $candidate -c 'import hermes_cli,websockets,yaml,ruamel.yaml' 2>$null
        if ($LASTEXITCODE -eq 0) { $bridgePython = $candidate; break }
    }
    if ($bridgePython) { break }
}
if (-not $bridgePython) { throw 'No managed Hermes Python with the Omher bridge dependencies was found.' }
$previousHermes = $env:HERMES_HOME
$previousOmh = $env:OMH_HOME
$previousPython = $env:OMHER_HERMES_PYTHON
$previousPath = $env:PATH
Push-Location $PSScriptRoot
try {
    $env:HERMES_HOME = $dataRoot
    $env:OMH_HOME = Join-Path $dataRoot 'omh'
    $env:OMHER_HERMES_PYTHON = $bridgePython
    $env:PATH = (Join-Path $env:LOCALAPPDATA 'omh\bin') + ';' + (Split-Path $hermes -Parent) + ';' + $previousPath
    @{ python=$bridgePython; hermes_home=$dataRoot; omh_home=$env:OMH_HOME; executable=$app } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dataRoot 'omher-runtime.json') -Encoding UTF8
    Start-Process -FilePath $app -WorkingDirectory $PSScriptRoot
    Write-Output 'Omher launched with the existing Hermes/OMH environment.'
} finally {
    $env:HERMES_HOME = $previousHermes
    $env:OMH_HOME = $previousOmh
    $env:OMHER_HERMES_PYTHON = $previousPython
    $env:PATH = $previousPath
    Pop-Location
}
