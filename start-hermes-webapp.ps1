[CmdletBinding()]
param([switch]$Status)

$ErrorActionPreference = 'Stop'
$profilePath = Join-Path $PSScriptRoot '.prototype\profiles\workstation'
$omhPath = Join-Path $PSScriptRoot '.prototype\omh'
if (-not (Test-Path -LiteralPath (Join-Path $profilePath 'config.yaml'))) {
    throw 'Configure the workstation profile first; see docs/prototype.md.'
}
$previousHermes = $env:HERMES_HOME
$previousOmh = $env:OMH_HOME
Push-Location $PSScriptRoot
try {
    $env:HERMES_HOME = $profilePath
    $env:OMH_HOME = $omhPath
    if ($Status) {
        & hermes webapp --status
    } else {
        & hermes webapp --host 127.0.0.1 --port 9120
    }
    if ($LASTEXITCODE -ne 0) { throw "Hermes Webapp exited with code $LASTEXITCODE" }
} finally {
    $env:HERMES_HOME = $previousHermes
    $env:OMH_HOME = $previousOmh
    Pop-Location
}
