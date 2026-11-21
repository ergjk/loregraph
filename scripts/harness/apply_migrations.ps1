# apply_migrations.ps1 - ordered migration runner with ledger (T-093). No dependencies.
[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)][string]$Database,
  [string]$DataDir = 'D:\loregraph-pg-acceptance\data',
  [int]$Port = 55432,
  [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin'
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$psql = Join-Path $PgBin 'psql.exe'
$pwFile = Join-Path (Split-Path -Parent $DataDir) 'pw.txt'
$env:PGPASSWORD = (Get-Content $pwFile -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'
function Sql([string]$q) { & $psql -h 127.0.0.1 -p $Port -U loregraph -d $Database -w -v ON_ERROR_STOP=1 -q -t -A -c $q; if ($LASTEXITCODE -ne 0) { throw "psql failed: $q" } }
$files = Get-ChildItem (Join-Path $repo 'migrations') -Filter '*.sql' | Sort-Object Name
foreach ($f in $files) {
  $version = ($f.BaseName -split '_')[0]
  $hash = (Get-FileHash $f.FullName -Algorithm SHA256).Hash
  $ledgerExists = (Sql "SELECT to_regclass('admin.schema_migration') IS NOT NULL;").Trim()
  if ($ledgerExists -eq 't') {
    $already = (Sql ("SELECT count(*) FROM admin.schema_migration WHERE version='" + $version + "';")).Trim()
    if ($already -eq '1') { Write-Host ("SKIP  " + $f.Name); continue }
  }
  & $psql -h 127.0.0.1 -p $Port -U loregraph -d $Database -w -v ON_ERROR_STOP=1 -q -f $f.FullName
  if ($LASTEXITCODE -ne 0) { throw ("migration failed: " + $f.Name) }
  $ledgerExists = (Sql "SELECT to_regclass('admin.schema_migration') IS NOT NULL;").Trim()
  if ($ledgerExists -eq 't') {
    Sql ("SELECT admin.lg_record_migration('" + $version + "','" + $f.Name + "','" + $hash + "');") | Out-Null
  }
  Write-Host ("APPLY " + $f.Name)
}
Write-Host 'MIGRATIONS_OK'
