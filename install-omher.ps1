[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$version = '1.3.10'
$expectedHash = '9f2197b3715d90c2450cc32f25fe38f382daddd010fe53cffe42bd0873af707a'
$name = "omher-$version-windows-x64-setup.exe"
$baseUrl = "https://github.com/rlaope/oh-my-hermes/releases/download/omher-v$version"
$downloads = Join-Path $PSScriptRoot '.prototype\downloads'
New-Item -ItemType Directory -Path $downloads -Force | Out-Null
$installer = Join-Path $downloads $name
if (-not (Test-Path -LiteralPath $installer)) { Invoke-WebRequest -Uri "$baseUrl/$name" -OutFile $installer -UseBasicParsing }
$actualHash = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualHash -ne $expectedHash) { throw 'The Omher installer SHA-256 does not match the pinned official release asset.' }
$checksums = (Invoke-WebRequest -Uri "$baseUrl/SHA256SUMS.txt" -UseBasicParsing).Content
if ($checksums -is [byte[]]) { $checksums = [Text.Encoding]::UTF8.GetString($checksums) }
if ($checksums -notmatch ([regex]::Escape($expectedHash) + '\s+\*?' + [regex]::Escape($name))) {
    throw 'The release SHA256SUMS does not contain the expected installer hash.'
}
$destination = Join-Path $env:LOCALAPPDATA 'omher'
if (-not (Test-Path -LiteralPath (Join-Path $destination 'omher.exe'))) {
    $install = Start-Process -FilePath $installer -ArgumentList @('/S', "/D=$destination") -WindowStyle Hidden -Wait -PassThru
    if ($install.ExitCode -ne 0) { throw "Omher installer exited with code $($install.ExitCode)" }
}
$exe = Join-Path $destination 'omher.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'The installer did not produce the expected omher.exe.' }
@{ version=$version; source="$baseUrl/$name"; sha256=$actualHash; executable=$exe; installed_at=(Get-Date).ToUniversalTime().ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $PSScriptRoot '.prototype\omher-install.json') -Encoding UTF8
Write-Output "Omher $version installed: $exe (SHA-256 verified)."
