param(
    [Parameter(Mandatory=$true)][string]$Backup,
    [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin'
)
$ErrorActionPreference = 'Stop'
$Backup = (Resolve-Path -LiteralPath $Backup).Path
$expected = ((Get-Content -LiteralPath "$Backup.sha256" -Raw).Trim() -split '\s+')[0]
if ($expected -notmatch '^[a-fA-F0-9]{64}$' -or (Get-FileHash -LiteralPath $Backup -Algorithm SHA256).Hash -ne $expected) { throw 'Backup checksum mismatch.' }
$psql = Join-Path $PgBin 'psql.exe'
$restore = Join-Path $PgBin 'pg_restore.exe'
if (!(Test-Path $psql) -or !(Test-Path $restore)) { throw 'PostgreSQL utilities not found.' }
$target = 'bih_recovery_' + [guid]::NewGuid().ToString('N')
$admin = Get-Credential -UserName 'postgres' -Message 'Enter local PostgreSQL administrator credential for isolated recovery'
if (!$admin -or $admin.UserName -ne 'postgres') { throw 'Expected postgres administrator.' }
$old = $env:PGPASSWORD
try {
    $env:PGPASSWORD = $admin.GetNetworkCredential().Password
    & $psql -X -h 127.0.0.1 -p 5434 -U postgres -w -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE $target TEMPLATE template0"
    if ($LASTEXITCODE -ne 0) { throw 'Recovery database creation failed.' }
    Write-Host "Isolated recovery database: $target"
    & $psql -X -h 127.0.0.1 -p 5434 -U postgres -w -d postgres -v ON_ERROR_STOP=1 -c "REVOKE CONNECT ON DATABASE $target FROM PUBLIC"
    if ($LASTEXITCODE -ne 0) { throw 'Recovery database access restriction failed.' }
    & $restore -h 127.0.0.1 -p 5434 -U postgres -w -d $target --exit-on-error --single-transaction --no-owner --no-privileges $Backup
    if ($LASTEXITCODE -ne 0) { throw 'Restore failed; isolated database retained for inspection.' }
    & $psql -X -h 127.0.0.1 -p 5434 -U postgres -w -d $target -v ON_ERROR_STOP=1 -c "SELECT current_database(); SELECT count(*) AS captures, sum(accepted_records) AS accepted, sum(rejected_records) AS rejected FROM historical_captures; SELECT sum(candidate_lines) AS candidate_games FROM historical_hourly_counts; SELECT count(*) AS migrations FROM schema_migrations; SELECT center_id,league_fee,recreational_fee,games_per_session,league_share,complimentary_share FROM center_scenario_settings;"
    if ($LASTEXITCODE -ne 0) { throw 'Recovery reconciliation query failed.' }
    Write-Host "Restore completed. Compare counts and settings with the backup-time baseline. Database retained: $target"
} finally {
    $env:PGPASSWORD = $old
    Remove-Variable admin -ErrorAction SilentlyContinue
}
