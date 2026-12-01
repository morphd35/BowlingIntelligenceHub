param([switch]$Reset)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'This initializer requires Windows.' }
$folder = Join-Path $env:LOCALAPPDATA 'DigitalEdgeSolutions\BowlingIntelligenceHub'
$file = Join-Path $folder 'database-credential.xml'
if ($Reset -or -not (Test-Path -LiteralPath $file)) {
    $credential = Get-Credential -UserName 'bih_app' -Message 'Enter BIH database password'
    if ($null -eq $credential -or $credential.UserName -ne 'bih_app') { throw 'Expected bih_app credential.' }
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    $credential | Export-Clixml -LiteralPath $file
}
$credential = Import-Clixml -LiteralPath $file
if ($credential -isnot [System.Management.Automation.PSCredential] -or $credential.UserName -ne 'bih_app') { throw 'Invalid stored BIH credential.' }
try {
    $encoded = [uri]::EscapeDataString($credential.GetNetworkCredential().Password)
    $env:DATABASE_URL = "postgresql://bih_app:${encoded}@127.0.0.1:5434/bowlingintelligencehub"
    Write-Host 'BIH database connection configured for this terminal. Run python -m bih.db_check to verify.'
} finally {
    Remove-Variable encoded,credential -ErrorAction SilentlyContinue
}
