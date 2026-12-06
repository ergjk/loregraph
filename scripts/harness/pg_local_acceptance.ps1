# pg_local_acceptance.ps1 - Native PostgreSQL 18 acceptance harness (N3, no Docker).
# ASCII-only script (Windows PowerShell 5.1 safe). See docs/plans/N3_PG_ACCEPTANCE_PLAN.md.
[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)]
  [ValidateSet('init','start','stop','status','apply','smoke','cleanup','scenario','scenarios','n4','n4-e2e','model-e2e','n5','n6','n7','n8','cli','migrate','bench','dq','constraints','audit','wiki2','bench50k','all')]
  [string]$Action,
  [string]$DataDir = 'D:\loregraph-pg-acceptance\data',
  [int]$Port = 55432,
  [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin',
  [ValidateSet('PG-01','PG-02','PG-03','PG-04','PG-05','PG-06','PG-07','PG-08','PG-09','PG-10','PG-11','PG-12')]
  [string]$Scenario = 'PG-01',
  [string]$SamplePath = '',
  [switch]$KeepCluster
)

$ErrorActionPreference = 'Stop'
$BaseDir = Split-Path -Parent $DataDir
$PwFile  = Join-Path $BaseDir 'pw.txt'
$LogFile = Join-Path $BaseDir 'pg.log'

function Get-Bin([string]$name) {
  $p = Join-Path $PgBin ($name + '.exe')
  if (-not (Test-Path $p)) { throw "PostgreSQL binary not found: $p" }
  return $p
}
function Invoke-Pg([string]$exe, [string[]]$argv, [switch]$Quiet) {
  $out = & $exe @argv 2>&1
  $code = $LASTEXITCODE
  if (-not $Quiet) { $out | ForEach-Object { Write-Host $_ } }
  if ($code -ne 0) { throw "$exe failed (exit $code): $($argv -join ' ')" }
  return $out
}
function Assert-OutsideWorkspace([string]$path) {
  $repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
  $full = [System.IO.Path]::GetFullPath($path)
  if ($full.StartsWith($repo, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "DataDir must be outside the repository: $full"
  }
}
function Get-Password {
  if (-not (Test-Path $PwFile)) {
    New-Item -ItemType Directory -Force -Path $BaseDir | Out-Null
    $pw = ([guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N'))
    Set-Content -Path $PwFile -Value $pw -Encoding ascii
  }
  return (Get-Content -Path $PwFile -Raw).Trim()
}
function Assert-Stopped {
  $pgctl = Get-Bin 'pg_ctl'
  & $pgctl -D $DataDir status *> $null
  if ($LASTEXITCODE -eq 0) { throw "cluster is running; stop it first" }
}

function Do-Init {
  Assert-OutsideWorkspace $DataDir
  if (Test-Path (Join-Path $DataDir 'PG_VERSION')) { throw "cluster already initialized: $DataDir" }
  New-Item -ItemType Directory -Force -Path $DataDir | Out-Null
  $pw = Get-Password
  $initdb = Get-Bin 'initdb'
  Invoke-Pg $initdb @('-D', $DataDir, '-U', 'loregraph', ('--pwfile=' + $PwFile),
                      '--auth=scram-sha-256', '-E', 'UTF8', '--locale=C') -Quiet
  Add-Content -Path (Join-Path $DataDir 'postgresql.conf') -Value @"
# LoreGraph acceptance (N3)
listen_addresses = '127.0.0.1'
port = $Port
max_connections = 20
"@
  @"
# TYPE  DATABASE  USER  ADDRESS       METHOD
local   all       all                 scram-sha-256
host    all       all   127.0.0.1/32  scram-sha-256
host    all       all   ::1/128       scram-sha-256
"@ | Set-Content -Path (Join-Path $DataDir 'pg_hba.conf') -Encoding ascii
  Write-Host "INIT_OK $DataDir port=$Port"
}

function Do-Start {
  $pgctl = Get-Bin 'pg_ctl'
  # Direct invocation only: no output capture (pipe) and no Start-Process -Wait
  # (which waits for the spawned postgres child). pg_ctl writes to console and exits.
  & $pgctl -D $DataDir -l $LogFile start
  if ($LASTEXITCODE -ne 0) { throw "pg_ctl start failed (exit $LASTEXITCODE)" }
  Start-Sleep -Seconds 2
  $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
  if (-not $conn) { throw "port $Port not listening after start" }
  Write-Host "START_OK pid=$($conn[0].OwningProcess) port=$Port"
}

function Do-Stop {
  $pgctl = Get-Bin 'pg_ctl'
  & $pgctl -D $DataDir stop -m fast
  $code = $LASTEXITCODE
  Start-Sleep -Seconds 1
  Write-Host "STOP_EXIT=$code"
  if ($code -ne 0) { throw "pg_ctl stop failed (exit $code)" }
}

function Do-Status {
  $pgctl = Get-Bin 'pg_ctl'
  & $pgctl -D $DataDir status
  Write-Host "STATUS_EXIT=$LASTEXITCODE"
}

function Invoke-Psql([string]$database, [string]$sql, [switch]$Quiet) {
  $psql = Get-Bin 'psql'
  $env:PGPASSWORD = Get-Password
  $env:PGCLIENTENCODING = 'UTF8'
  $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  $out = & $psql -h 127.0.0.1 -p $Port -U loregraph -d $database -w -v ON_ERROR_STOP=1 -t -A -c $sql 2>&1
  $code = $LASTEXITCODE
  $ErrorActionPreference = $oldEap
  $env:PGPASSWORD = $null
  if (-not $Quiet) { $out | ForEach-Object { Write-Host $_ } }
  if ($code -ne 0) { throw "psql failed (exit $code): $sql" }
  return $out
}

function Invoke-SqlFile([string]$database, [string]$file) {
  if (-not (Test-Path $file)) { throw "SQL file not found: $file" }
  $psql = Get-Bin 'psql'
  $env:PGPASSWORD = Get-Password
  $env:PGCLIENTENCODING = 'UTF8'
  $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  $out = & $psql -h 127.0.0.1 -p $Port -U loregraph -d $database -w -v ON_ERROR_STOP=1 -f $file 2>&1
  $code = $LASTEXITCODE
  $ErrorActionPreference = $oldEap
  $env:PGPASSWORD = $null
  $out | ForEach-Object { Write-Host $_ }
  if ($code -ne 0) { throw "psql -f $file failed (exit $code)" }
}

function Do-Apply {
  $repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\001_runtime.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\002_runtime_functions.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\003_runtime_guards.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\004_derived.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\005_domain.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\006_narrative.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\007_wiki.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\008_ledger.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\009_constraints.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\010_audit_triggers.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\011_wiki_detail.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\012_perf_indexes.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\013_work_document_version.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\014_version_alignment.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\015_correction_workflow.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\016_contract_views.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\017_evidence_quote.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\018_extraction_run_versions.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\019_work_import_run.sql')
  Invoke-SqlFile 'postgres' (Join-Path $repo 'migrations\020_entity_contract_work.sql')
  Write-Host "APPLY_OK"
}

function Do-Smoke {
  $v = Invoke-Psql 'postgres' 'SELECT version();'
  Write-Host "VERSION: $v"
  $tables = Invoke-Psql 'postgres' "SELECT count(*) FROM information_schema.tables WHERE table_schema='runtime';"
  Write-Host "RUNTIME_TABLES: $tables"
  $fn = Invoke-Psql 'postgres' "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='runtime';"
  Write-Host "RUNTIME_FUNCTIONS: $fn"
  Write-Host "SMOKE_OK"
}

function New-TestDb([string]$db) {
  Invoke-Psql 'postgres' ("DROP DATABASE IF EXISTS " + $db + " WITH (FORCE);") | Out-Null
  Invoke-Psql 'postgres' ("CREATE DATABASE " + $db + ";") | Out-Null
  $repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
  foreach ($m in @('001_runtime.sql','002_runtime_functions.sql','003_runtime_guards.sql','004_derived.sql','005_domain.sql','006_narrative.sql','007_wiki.sql','008_ledger.sql','009_constraints.sql','010_audit_triggers.sql','011_wiki_detail.sql','012_perf_indexes.sql')) {
    Invoke-SqlFile $db (Join-Path $repo ('migrations\' + $m))
  }
  # record ledger entries (simulates migration runner; keeps data_quality/dq consistent)
  foreach ($m in (Get-ChildItem (Join-Path $repo 'migrations') -Filter '*.sql' | Sort-Object Name)) {
    $version = ($m.BaseName -split '_')[0]
    $hash = (Get-FileHash $m.FullName -Algorithm SHA256).Hash
    Invoke-Psql $db ("SELECT admin.lg_record_migration('" + $version + "','" + $m.Name + "','" + $hash + "');") | Out-Null
  }
}
function Remove-TestDb([string]$db) {
  try { Invoke-Psql 'postgres' ("DROP DATABASE IF EXISTS " + $db + " WITH (FORCE);") | Out-Null } catch { }
}
function Get-RepoRoot { return (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path }
function Invoke-ScenarioSql([string]$db, [string]$file) {
  $full = Join-Path (Get-RepoRoot) ('tests\pg\' + $file)
  if (-not (Test-Path $full)) { throw "scenario sql not found: $full" }
  Invoke-SqlFile $db $full
}
function Write-ScenarioEvidence([string]$id, [string]$text) {
  $dir = Join-Path $BaseDir ('evidence\N3-PG\' + $id)
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  Set-Content -Path (Join-Path $dir 'output.txt') -Value $text -Encoding UTF8
}
function Do-Scenario([string]$id) {
  $db = 'lg_test_' + ($id -replace '-','').ToLower()
  $log = New-Object System.Text.StringBuilder
  [void]$log.AppendLine("SCENARIO $id db=$db port=$Port")
  $ok = $false
  try {
    New-TestDb $db
    switch ($id) {
      'PG-01' {
        Invoke-ScenarioSql $db 'PG-01a.sql'
        $pgctl = Get-Bin 'pg_ctl'
        & $pgctl -D $DataDir stop -m immediate
        $codeStop = $LASTEXITCODE
        Start-Sleep -Seconds 1
        & $pgctl -D $DataDir -l $LogFile start
        if ($LASTEXITCODE -ne 0) { throw ('restart after immediate stop failed (stop=' + $codeStop + ')') }
        Start-Sleep -Seconds 2
        Invoke-ScenarioSql $db 'PG-01b.sql'
      }
      'PG-07' {
        Invoke-ScenarioSql $db 'PG-07_setup.sql'
        $dump = Join-Path $BaseDir ('pg07-' + $db + '.dump')
        $dumpExe = Get-Bin 'pg_dump'
        $env:PGPASSWORD = Get-Password
        $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
        & $dumpExe -h 127.0.0.1 -p $Port -U loregraph -d $db -f $dump
        $ErrorActionPreference = $oldEap
        if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed' }
        $db2 = $db + '_restore'
        Invoke-Psql 'postgres' ("DROP DATABASE IF EXISTS " + $db2 + " WITH (FORCE);") | Out-Null
        Invoke-Psql 'postgres' ("CREATE DATABASE " + $db2 + ";") | Out-Null
        $psqlExe = Get-Bin 'psql'
        $env:PGPASSWORD = Get-Password
        $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
        & $psqlExe -h 127.0.0.1 -p $Port -U loregraph -d $db2 -w -v ON_ERROR_STOP=1 -f $dump
        $code2 = $LASTEXITCODE; $ErrorActionPreference = $oldEap
        if ($code2 -ne 0) { throw 'restore failed' }
        $env:PGPASSWORD = $null
        Invoke-ScenarioSql $db2 'PG-07_verify.sql'
        Remove-TestDb $db2
        Remove-Item -Force $dump -ErrorAction SilentlyContinue
      }
      'PG-08' {
        Invoke-ScenarioSql $db 'PG-08_migration.sql'
        Invoke-ScenarioSql $db 'PG-08_verify_applied.sql'
        Invoke-ScenarioSql $db 'PG-08_rollback.sql'
        Invoke-ScenarioSql $db 'PG-08_verify_rolledback.sql'
      }
      default {
        Invoke-ScenarioSql $db ($id + '.sql')
      }
    }
    $ok = $true
    [void]$log.AppendLine("RESULT: PASS")
  } catch {
    [void]$log.AppendLine("RESULT: FAIL - " + $_.Exception.Message)
    throw
  } finally {
    Remove-TestDb $db
    Write-ScenarioEvidence $id $log.ToString()
  }
  Write-Host ("SCENARIO_RESULT " + $id + " PASS")
}
function Do-Scenarios {
  $ids = @('PG-01','PG-02','PG-03','PG-04','PG-05','PG-06','PG-07','PG-08','PG-09','PG-10','PG-11','PG-12')
  $passed = 0; $failed = @()
  foreach ($s in $ids) {
    try { Do-Scenario $s; $passed++ } catch { $failed += $s; Write-Host ("SCENARIO_RESULT " + $s + " FAIL: " + $_.Exception.Message) }
  }
  $summary = "SCENARIOS_TOTAL=$($ids.Count) PASSED=$passed FAILED=$($failed.Count) FAILED_IDS=$($failed -join ',')"
  Write-Host $summary
  $dir = Join-Path $BaseDir 'evidence\N3-PG'
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  Set-Content -Path (Join-Path $dir 'SUMMARY.txt') -Value $summary -Encoding UTF8
  if ($failed.Count -gt 0) { throw ("scenarios failed: " + ($failed -join ',')) }
}


function Do-N4 {
  Do-Init
  Do-Start
  try {
    Do-Apply
    $repo = Get-RepoRoot
    Invoke-SqlFile 'postgres' (Join-Path $repo 'tests\pg\N4-01_schema.sql')
    Write-Host 'N4_OK'
  } finally {
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-N4E2E {
  Do-Init
  Do-Start
  $db = 'lg_n4_e2e'
  try {
    New-TestDb $db
    $repo = Get-RepoRoot
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw 'python not found (no dependency install allowed)' }
    $psql = Get-Bin 'psql'
    $env:PGPASSWORD = Get-Password
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $sample = if ($SamplePath) { $SamplePath } else { Join-Path $repo 'tests\data\sample_story.txt' }
    $out = & $py.Source (Join-Path $repo 'src\loregraph\pipeline.py') --text $sample --database $db --host 127.0.0.1 --port $Port --user loregraph --psql $psql 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "pipeline failed (exit $code)" }
    if (-not $SamplePath) { Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N4-02_e2e.sql') }
    Write-Host 'N4_E2E_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-ModelE2E {
  Do-Init
  Do-Start
  $db = 'lg_model_e2e'
  try {
    New-TestDb $db
    $repo = Get-RepoRoot
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw 'python not found' }
    $psql = Get-Bin 'psql'
    $sample = if ($SamplePath) { $SamplePath } else { 'D:\loregraph-data\samples\fused_renamed\text.txt' }
    if (-not (Test-Path $sample)) { throw "sample not found: $sample" }
    $env:PGPASSWORD = Get-Password
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out = & $py.Source (Join-Path $repo 'src\loregraph\model_extract.py') --sample $sample --database $db --host 127.0.0.1 --port $Port --user loregraph --psql $psql 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "model extraction failed (exit $code)" }
    Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N4-03_model.sql')
    Write-Host 'MODEL_E2E_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-N5 {
  Do-Init
  Do-Start
  $db = 'lg_n5_test'
  try {
    New-TestDb $db
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N5-01_rks.sql')
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N5-02_conflict.sql')
    Write-Host 'N5_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-N6 {
  Do-Init
  Do-Start
  $db = 'lg_n6_test'
  try {
    New-TestDb $db
    $repo = Get-RepoRoot
    Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N6-01_seed.sql')
    Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N6-02_views.sql')
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw 'python not found' }
    $psql = Get-Bin 'psql'
    $outDir = Join-Path $repo 'artifacts\wiki'
    $env:PGPASSWORD = Get-Password
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out = & $py.Source (Join-Path $repo 'src\loregraph\wiki.py') --database $db --out $outDir --host 127.0.0.1 --port $Port --user loregraph --psql $psql 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "wiki generation failed (exit $code)" }
    foreach ($f in @('wiki.json','timeline.json','graph.json','search_demo.json','index.html')) {
      if (-not (Test-Path (Join-Path $outDir $f))) { throw "missing generated file: $f" }
    }
    Write-Host 'N6_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-N7 {
  Do-Init
  Do-Start
  $db = 'lg_n7_test'
  try {
    New-TestDb $db
    $repo = Get-RepoRoot
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw 'python not found' }
    $psql = Get-Bin 'psql'
    $sample = 'D:\loregraph-data\samples\fused_renamed\text.txt'
    $extractJson = 'D:\loregraph-pg-acceptance\model_extract_n7.json'
    $env:PGPASSWORD = Get-Password
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out1 = & $py.Source (Join-Path $repo 'src\loregraph\model_extract.py') --sample $sample --database $db --host 127.0.0.1 --port $Port --user loregraph --psql $psql --save-json $extractJson 2>&1
    $code1 = $LASTEXITCODE
    if ($code1 -eq 0) {
      Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N7-01_rks_leakage.sql')
      $metricsDir = Join-Path $repo 'artifacts\evidence\N7'
      New-Item -ItemType Directory -Force -Path $metricsDir | Out-Null
      $out2 = & $py.Source (Join-Path $repo 'src\loregraph\eval.py') --extraction $extractJson --gold (Join-Path $repo 'tests\data\gold_fused_4ch.json') --aliases (Join-Path $repo 'tests\data\aliases_fused.json') --out (Join-Path $metricsDir 'metrics.json') --database $db --host 127.0.0.1 --port $Port --user loregraph --psql $psql --rks-leakage 0.0 2>&1
      $code2 = $LASTEXITCODE
    } else { $code2 = 99; $out2 = @() }
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    $out1 | ForEach-Object { Write-Host $_ }
    $out2 | ForEach-Object { Write-Host $_ }
    if ($code1 -ne 0) { throw "model extraction failed (exit $code1)" }
    if ($code2 -ne 0) { throw "evaluation failed (exit $code2)" }
    Write-Host 'N7_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-N8 {
  Do-Init
  Do-Start
  $db = 'lg_n8_test'
  $db2 = 'lg_n8_restore'
  $dump = 'D:\loregraph-pg-acceptance\n8-backup.dump'
  try {
    New-TestDb $db
    Invoke-Psql $db "INSERT INTO source.novel(novel_id,title) VALUES ('n8-backup','N8 Backup');" | Out-Null
    $psql = Get-Bin 'psql'; $dumpExe = Get-Bin 'pg_dump'
    $env:PGPASSWORD = Get-Password
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    & $dumpExe -h 127.0.0.1 -p $Port -U loregraph -d $db -f $dump
    $codeDump = $LASTEXITCODE
    Invoke-Psql 'postgres' ("DROP DATABASE IF EXISTS " + $db2 + " WITH (FORCE);") | Out-Null
    Invoke-Psql 'postgres' ("CREATE DATABASE " + $db2 + ";") | Out-Null
    $env:PGPASSWORD = Get-Password
    & $psql -h 127.0.0.1 -p $Port -U loregraph -d $db2 -w -v ON_ERROR_STOP=1 -f $dump | Out-Null
    $codeRestore = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    if ($codeDump -ne 0 -or $codeRestore -ne 0) { throw "backup/restore failed (dump=$codeDump restore=$codeRestore)" }
    $n = Invoke-Psql $db2 "SELECT count(*) FROM source.novel WHERE novel_id='n8-backup';"
    if ("$n".Trim() -ne '1') { throw "restore verification failed (count=$n)" }
    Remove-Item -Force $dump -ErrorAction SilentlyContinue
    $repo = Get-RepoRoot
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out = & $py.Source (Join-Path $repo 'src\loregraph\release_check.py') 2>&1
    $codeCheck = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $out | ForEach-Object { Write-Host $_ }
    if ($codeCheck -ne 0) { throw "release check failed (exit $codeCheck)" }
    Write-Host 'N8_OK'
  } finally {
    Remove-TestDb $db; Remove-TestDb $db2
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-CLI {
  Do-Init
  Do-Start
  $db = 'lg_cli_test'
  try {
    New-TestDb $db
    $repo = Get-RepoRoot
    Invoke-SqlFile $db (Join-Path $repo 'tests\pg\N6-01_seed.sql')
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { throw 'python not found' }
    $env:PGHOST = '127.0.0.1'; $env:PGPORT = "$Port"; $env:PGUSER = 'loregraph'; $env:PGDATABASE = $db
    $env:PGPASSWORD = Get-Password
    $env:LOREGRAPH_PSQL = (Get-Bin 'psql')
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out = & $py.Source (Join-Path $repo 'tests\cli\test_cli.py') 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    $env:PGPASSWORD = $null
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "cli e2e failed (exit $code)" }
    Write-Host 'CLI_OK'
  } finally {
    Remove-TestDb $db
    if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
  }
}

function Do-Migrate {
  Do-Init; Do-Start
  $db = 'lg_migrate_test'
  try {
    New-TestDb $db | Out-Null
    $script = Join-Path (Get-RepoRoot) 'scripts\harness\apply_migrations.ps1'
    & powershell -NoProfile -ExecutionPolicy Bypass -File $script -Database $db -DataDir $DataDir -Port $Port -PgBin $PgBin
    & powershell -NoProfile -ExecutionPolicy Bypass -File $script -Database $db -DataDir $DataDir -Port $Port -PgBin $PgBin | Out-Null
    $n = Invoke-Psql $db "SELECT count(*) FROM admin.schema_migration;"
    $expected = (Get-ChildItem (Join-Path (Get-RepoRoot) 'migrations') -Filter '*.sql').Count
    if ("$n".Trim() -ne "$expected") { throw "ledger count expected $expected, got $n" }
    Remove-TestDb $db
    Write-Host 'MIGRATE_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}
function Do-Bench {
  Do-Init; Do-Start
  $db = 'lg_bench_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N8-02_bench.sql')
    Write-Host 'BENCH_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}
function Do-DQ {
  Do-Init; Do-Start
  $db = 'lg_dq_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N6-01_seed.sql')
    $repo = Get-RepoRoot
    $outDir = Join-Path $repo 'artifacts\evidence\DATAOPS'
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null
    $env:PGPASSWORD = Get-Password
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $out = & $py.Source (Join-Path $repo 'src\loregraph\data_quality.py') --database $db --out (Join-Path $outDir 'dq.json') 2>&1
    $code = $LASTEXITCODE; $ErrorActionPreference = $oldEap; $env:PGPASSWORD = $null
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0) { throw "dq failed (exit $code)" }
    Write-Host 'DQ_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}

function Do-Constraints {
  Do-Init; Do-Start
  $db = 'lg_constraints_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N9-01_constraints.sql')
    Write-Host 'CONSTRAINTS_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}

function Do-Audit {
  Do-Init; Do-Start
  $db = 'lg_audit_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N9-02_audit.sql')
    Write-Host 'AUDIT_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}

function Do-Wiki2 {
  Do-Init; Do-Start
  $db = 'lg_wiki2_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N6-01_seed.sql')
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N10-01_wiki_detail.sql')
    Write-Host 'WIKI2_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}

function Do-Bench50K {
  Do-Init; Do-Start
  $db = 'lg_bench50k_test'
  try {
    New-TestDb $db | Out-Null
    Invoke-SqlFile $db (Join-Path (Get-RepoRoot) 'tests\pg\N8-03_bench50k.sql')
    Write-Host 'BENCH50K_OK'
  } finally { Remove-TestDb $db; if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop } }
}
function Do-Cleanup {
  $pgctl = Get-Bin 'pg_ctl'
  cmd /c "`"$pgctl`" -D `"$DataDir`" status >nul 2>&1"
  if ($LASTEXITCODE -eq 0) {
    & $pgctl -D $DataDir stop -m fast
    Start-Sleep -Seconds 1
  }
  if (Test-Path $DataDir) { Remove-Item -Recurse -Force $DataDir }
  Remove-Item -Force $PwFile -ErrorAction SilentlyContinue
  Write-Host "CLEANUP_OK (data dir removed; password removed)"
}

switch ($Action) {
  'init'    { Do-Init }
  'start'   { Do-Start }
  'stop'    { Do-Stop }
  'status'  { Do-Status }
  'apply'   { Do-Apply }
  'smoke'   { Do-Smoke }
  'cleanup' { Do-Cleanup }
  'scenario' { Do-Scenario $Scenario }
  'n4' { Do-N4 }
  'n4-e2e' { Do-N4E2E }
  'model-e2e' { Do-ModelE2E }
  'n5' { Do-N5 }
  'n6' { Do-N6 }
  'n7' { Do-N7 }
  'n8' { Do-N8 }
  'cli' { Do-CLI }
  'migrate' { Do-Migrate }
  'bench' { Do-Bench }
  'dq' { Do-DQ }
  'constraints' { Do-Constraints }
  'audit' { Do-Audit }
  'wiki2' { Do-Wiki2 }
  'bench50k' { Do-Bench50K }
  'scenarios' {
    Do-Start
    try { Do-Scenarios } finally {
      if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
    }
  }
  'all' {
    Do-Init; Do-Start
    try { Do-Apply; Do-Smoke } finally {
      if (-not $KeepCluster) { Do-Cleanup } else { Do-Stop }
    }
  }
}
