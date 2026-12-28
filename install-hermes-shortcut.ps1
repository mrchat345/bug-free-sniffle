[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$desktop = [Environment]::GetFolderPath('Desktop')
$target = Join-Path $desktop 'Hermes OMH.lnk'
if (Test-Path -LiteralPath $target) { throw "A shortcut already exists at $target; it was not replaced." }
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($target)
$shortcut.TargetPath = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$shortcut.Arguments = '-NoProfile -File "' + (Join-Path $PSScriptRoot 'start-hermes-desktop.ps1') + '"'
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.Description = 'Official Hermes Desktop with OMH and the existing OmniRoute gateway'
$shortcut.WindowStyle = 7
$hermes = (Get-Command hermes -ErrorAction Stop).Source
$installRoot = Split-Path (Split-Path $hermes -Parent) -Parent
$icon = Join-Path $installRoot 'hermes-agent\apps\desktop\release\win-unpacked\Hermes.exe'
if (Test-Path -LiteralPath $icon) { $shortcut.IconLocation = "$icon,0" }
$shortcut.Save()
Write-Output "Shortcut created: $target"
