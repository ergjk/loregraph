param(
  [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin',
  [string]$HostName = '127.0.0.1',
  [int]$Port = 55432,
  [string]$User = 'loregraph',
  [string]$Database = 'lg_p1_down_test',
  [string]$PasswordFile = 'D:\loregraph-pg-acceptance\pw.txt'
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$psql = Join-Path $PgBin 'psql.exe'
$createdb = Join-Path $PgBin 'createdb.exe'
$dropdb = Join-Path $PgBin 'dropdb.exe'
if (Test-Path $PasswordFile) {
  $env:PGPASSWORD = (Get-Content -Path $PasswordFile -Raw).Trim()
} else {
  throw "password file not found: $PasswordFile"
}

& $dropdb -h $HostName -p $Port -U $User --if-exists --force $Database 2>$null
& $createdb -h $HostName -p $Port -U $User $Database
if ($LASTEXITCODE -ne 0) { throw "createdb failed: $LASTEXITCODE" }

try {
  & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\harness\apply_migrations.ps1') -Database $Database
  if ($LASTEXITCODE -ne 0) { throw "apply_migrations failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f (Join-Path $root 'migrations\rollback\019_parent_document_guard_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "down script failed: $LASTEXITCODE" }

  # Re-running down on an already-rolled-back database must remain a no-op.
  & $psql -h $HostName -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f (Join-Path $root 'migrations\rollback\019_parent_document_guard_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "second 019 down failed (not idempotent): $LASTEXITCODE" }
  Write-Output 'DOWN_RERUN_OK'

  & $psql -h $HostName -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f (Join-Path $root 'tests\pg\P1-02_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "down fixture failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f (Join-Path $root 'migrations\019_parent_document_guard.sql')
  if ($LASTEXITCODE -ne 0) { throw "re-apply 019 failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f (Join-Path $root 'tests\pg\P1-02_parent_guard.sql')
  if ($LASTEXITCODE -ne 0) { throw "guard regression failed: $LASTEXITCODE" }
}
finally {
  & $dropdb -h $HostName -p $Port -U $User --if-exists --force $Database 2>$null
}
Write-Output 'P1_PARENT_GUARD_DOWN_PATH_OK'
