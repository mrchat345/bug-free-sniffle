[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$dataRoot = Join-Path $PSScriptRoot '.prototype'
$profilePath = Join-Path $dataRoot 'profiles\workstation\config.yaml'
if (-not (Test-Path -LiteralPath $profilePath)) { throw 'Configure the workstation profile first.' }
$previousHermes = $env:HERMES_HOME
$previousOmh = $env:OMH_HOME
Push-Location $PSScriptRoot
try {
    $env:HERMES_HOME = $dataRoot
    $env:OMH_HOME = Join-Path $dataRoot 'omh'
    $hermesExe = (Get-Command hermes -ErrorAction Stop).Source
    $installRoot = Split-Path (Split-Path $hermesExe -Parent) -Parent
    $packagedDesktop = Join-Path $installRoot 'hermes-agent\apps\desktop\release\win-unpacked\Hermes.exe'
    $launchArgs = @('-p', 'workstation', 'desktop', '--cwd', $PSScriptRoot)
    if (Test-Path -LiteralPath $packagedDesktop) { $launchArgs += '--skip-build' }
    & $hermesExe @launchArgs
    if ($LASTEXITCODE -ne 0) { throw "Hermes Desktop exited with code $LASTEXITCODE" }
} finally {
    $env:HERMES_HOME = $previousHermes
    $env:OMH_HOME = $previousOmh
    Pop-Location
}
