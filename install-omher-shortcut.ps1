[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$target = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Omher - Oh My Hermes.lnk'
if (Test-Path -LiteralPath $target) { throw "The shortcut already exists: $target" }
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($target)
$shortcut.TargetPath = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$shortcut.Arguments = '-NoProfile -File "' + (Join-Path $PSScriptRoot 'start-omher.ps1') + '"'
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.Description = 'Omher visual application with the configured Oh My Hermes framework'
$shortcut.IconLocation = (Join-Path $env:LOCALAPPDATA 'omher\omher.exe') + ',0'
$shortcut.WindowStyle = 7
$shortcut.Save()
Write-Output "Omher shortcut created: $target"
