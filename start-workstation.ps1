[CmdletBinding()]
param([switch]$Prototype, [switch]$Web, [switch]$Hermes, [int]$Port = 8766)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if ($Prototype) {
        & py -3 workstation.py serve --port $Port
    } elseif ($Web) {
        & (Join-Path $PSScriptRoot 'start-hermes-webapp.ps1')
    } elseif ($Hermes) {
        & (Join-Path $PSScriptRoot 'start-hermes-desktop.ps1')
    } else {
        & (Join-Path $PSScriptRoot 'start-omher.ps1')
    }
    if ($LASTEXITCODE -ne 0) { throw "Workstation exited with code $LASTEXITCODE" }
} finally { Pop-Location }
