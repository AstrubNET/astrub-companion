$ErrorActionPreference = 'Stop'

$installDir = Join-Path $env:ProgramData 'Astrub Companion'
$versionFile = Join-Path $installDir 'version'
$currentVersion = [version]'1.2.4'
if (Test-Path $versionFile) {
    try { $currentVersion = [version](Get-Content $versionFile -Raw).Trim().TrimStart('v') } catch {}
}

try {
    $headers = @{ Accept = 'application/vnd.github+json'; 'User-Agent' = 'Astrub-Companion-Updater/1.2.4' }
    $release = Invoke-RestMethod -Uri 'https://api.github.com/repos/AstrubNET/astrub-companion/releases/latest' -Headers $headers -TimeoutSec 15
    if ($release.draft -or $release.prerelease) { exit }
    $tag = [string]$release.tag_name
    if ($tag -notmatch '^v[0-9]+\.[0-9]+\.[0-9]+$') { exit }
    $latestVersion = [version]$tag.Substring(1)
    if ($latestVersion -le $currentVersion) { exit }
    $assetName = 'Astrub-Companion-Windows.zip'
    $assets = @($release.assets | Where-Object { $_.name -eq $assetName })
    $expectedUrl = "https://github.com/AstrubNET/astrub-companion/releases/download/$tag/$assetName"
    if ($assets.Count -ne 1 -or [string]$assets[0].browser_download_url -cne $expectedUrl) { throw 'Archive officielle Windows introuvable.' }
    $digest = [string]$assets[0].digest
    if ($digest -cnotmatch '^sha256:[0-9a-f]{64}$') { throw 'Empreinte SHA-256 absente ou invalide.' }
} catch { exit }

Add-Type -AssemblyName System.Windows.Forms
$choice = [System.Windows.Forms.MessageBox]::Show(
    "Astrub Companion $latestVersion est disponible.`r`n`r`nTélécharger et installer cette mise à jour maintenant ?",
    'Mise à jour Astrub Companion',
    'YesNo',
    'Information'
)
if ($choice -ne 'Yes') { exit }

$tempDir = Join-Path ([IO.Path]::GetTempPath()) ('astrub-companion-update-' + [guid]::NewGuid().ToString('N'))
try {
    New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
    $archive = Join-Path $tempDir $assetName
    Invoke-WebRequest -Uri $expectedUrl -OutFile $archive -UseBasicParsing -TimeoutSec 120
    $actualDigest = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualDigest -cne $digest.Substring(7)) { throw "L'archive téléchargée ne correspond pas à son empreinte SHA-256." }
    $unpacked = Join-Path $tempDir 'release'
    Expand-Archive -LiteralPath $archive -DestinationPath $unpacked -Force
    $installer = Join-Path $unpacked 'windows\Installer.ps1'
    $executable = Join-Path $unpacked 'windows\AstrubCompanion.exe'
    if (-not (Test-Path $installer) -or -not (Test-Path $executable)) { throw 'Archive Windows incomplète.' }
    $arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + $installer + '" -Update'
    $process = Start-Process powershell.exe -Verb RunAs -ArgumentList $arguments -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "L'installation a été annulée ou a échoué." }
    [System.Windows.Forms.MessageBox]::Show("Astrub Companion $latestVersion est installé.", 'Mise à jour Astrub Companion', 'OK', 'Information') | Out-Null
} catch {
    [System.Windows.Forms.MessageBox]::Show("Mise à jour impossible.`r`n$($_.Exception.Message)", 'Mise à jour Astrub Companion', 'OK', 'Error') | Out-Null
} finally {
    Remove-Item -LiteralPath $tempDir -Recurse -Force -ErrorAction SilentlyContinue
}
