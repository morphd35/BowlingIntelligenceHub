param(
    [string]$Destination = (Join-Path $env:LOCALAPPDATA 'DigitalEdgeSolutions\BowlingIntelligenceHub\backups'),
    [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin'
)
$ErrorActionPreference = 'Stop'
$dump = Join-Path $PgBin 'pg_dump.exe'
$restore = Join-Path $PgBin 'pg_restore.exe'
if (!(Test-Path $dump) -or !(Test-Path $restore)) { throw 'PostgreSQL tools not found; specify -PgBin.' }
if (!$env:DATABASE_URL) { throw 'Run Initialize-BihDatabase.ps1 first.' }
$uri = [uri]$env:DATABASE_URL
if ($uri.Scheme -ne 'postgresql' -or $uri.Host -ne '127.0.0.1' -or $uri.Port -ne 5434 -or $uri.AbsolutePath -ne '/bowlingintelligencehub' -or ($uri.UserInfo -split ':',2)[0] -ne 'bih_app' -or $uri.Query -or $uri.Fragment) { throw 'Unexpected BIH connection target.' }
New-Item -ItemType Directory -Path $Destination -Force | Out-Null
$name = 'bih-' + [datetime]::UtcNow.ToString('yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8) + '.dump'
$file = Join-Path $Destination $name
$partial = "$file.partial"
$old = $env:PGPASSWORD
try {
    $env:PGPASSWORD = [uri]::UnescapeDataString(($uri.UserInfo -split ':',2)[1])
    & $dump --host=127.0.0.1 --port=5434 --username=bih_app --dbname=bowlingintelligencehub --no-password --format=custom --file=$partial
    if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed.' }
    & $restore --list $partial | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Archive listing failed.' }
    Move-Item -LiteralPath $partial -Destination $file
    $hash = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
    Set-Content -LiteralPath "$file.sha256" -Value "$hash  $name" -Encoding ascii
    Write-Host "Backup: $file"
    Write-Host "SHA256: $hash"
} finally {
    $env:PGPASSWORD = $old
    if (Test-Path -LiteralPath $partial) { Remove-Item -LiteralPath $partial }
}
