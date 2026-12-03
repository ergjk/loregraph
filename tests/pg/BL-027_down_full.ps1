param(
  [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin',
  [string]$HostName = '127.0.0.1',
  [int]$Port = 55432,
  [string]$User = 'loregraph',
  [string]$Database = 'lg_p1_down_full',
  [string]$PasswordFile = 'D:\loregraph-pg-acceptance\pw.txt'
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$psql = Join-Path $PgBin 'psql.exe'
$createdb = Join-Path $PgBin 'createdb.exe'
$dropdb = Join-Path $PgBin 'dropdb.exe'
$env:PGPASSWORD = (Get-Content -Path $PasswordFile -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'

& $dropdb -h $HostName -p $Port -U $User --if-exists --force $Database 2>$null
& $createdb -h $HostName -p $Port -U $User $Database
if ($LASTEXITCODE -ne 0) { throw "createdb failed: $LASTEXITCODE" }

try {
  & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\harness\apply_migrations.ps1') -Database $Database
  if ($LASTEXITCODE -ne 0) { throw "apply 001-019 failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -f (Join-Path $root 'migrations\rollback\013_018_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "013-018 down failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -f (Join-Path $root 'tests\pg\BL-027_down_full_verify_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "down verification failed: $LASTEXITCODE" }

  # Second down must be a no-op on an already rolled-back database.
  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -f (Join-Path $root 'migrations\rollback\013_018_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "second 013-018 down failed (not idempotent): $LASTEXITCODE" }
  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -f (Join-Path $root 'tests\pg\BL-027_down_full_verify_down.sql')
  if ($LASTEXITCODE -ne 0) { throw "second down verification failed: $LASTEXITCODE" }
  Write-Output 'DOWN_RERUN_OK'

  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -c "DELETE FROM admin.schema_migration WHERE version >= '013';"
  if ($LASTEXITCODE -ne 0) { throw "ledger reset failed: $LASTEXITCODE" }

  & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\harness\apply_migrations.ps1') -Database $Database
  if ($LASTEXITCODE -ne 0) { throw "reapply 013-019 failed: $LASTEXITCODE" }

  & $psql -h $HostName -p $Port -U $User -d $Database -w -v ON_ERROR_STOP=1 -f (Join-Path $root 'tests\pg\BL-027_down_full_verify_up.sql')
  if ($LASTEXITCODE -ne 0) { throw "up verification failed: $LASTEXITCODE" }
}
finally {
  & $dropdb -h $HostName -p $Port -U $User --if-exists --force $Database 2>$null
}
Write-Output 'BL027_DOWN_FULL_OK'
