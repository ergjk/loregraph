# BL-027: prove that change-sequence allocation is serialized by the row lock.
# Local isolated cluster only. No schema change, no production access.
[CmdletBinding()]
param(
  [string]$Database = 'lg_p1_align',
  [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin',
  [string]$PwFile = 'D:\loregraph-pg-acceptance\pw.txt',
  [int]$Port = 55432,
  [string]$User = 'loregraph',
  [int]$HoldSeconds = 3
)
$ErrorActionPreference = 'Stop'
$psql = Join-Path $PgBin 'psql.exe'
$env:PGPASSWORD = (Get-Content $PwFile -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ('lg-bl027-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  $aSql = Join-Path $tmp 'a.sql'
  $bSql = Join-Path $tmp 'b.sql'
  $aOut = Join-Path $tmp 'a.out'
  $bOut = Join-Path $tmp 'b.out'
  $aErr = Join-Path $tmp 'a.err'
  $bErr = Join-Path $tmp 'b.err'
  @(
    'BEGIN;',
    'SELECT governance.next_change_seq() AS seq_a;',
    ('SELECT pg_sleep(' + $HoldSeconds + ');'),
    'COMMIT;'
  ) | Set-Content -Path $aSql -Encoding utf8
  @(
    'BEGIN;',
    'SELECT clock_timestamp() AS started;',
    'SELECT governance.next_change_seq() AS seq_b;',
    'COMMIT;'
  ) | Set-Content -Path $bSql -Encoding utf8

  $common = @('-h', '127.0.0.1', '-p', "$Port", '-U', $User, '-d', $Database,
              '-w', '-v', 'ON_ERROR_STOP=1', '-q', '-t', '-A', '-f')
  $a = Start-Process -FilePath $psql -ArgumentList ($common + $aSql) -PassThru -NoNewWindow `
       -RedirectStandardOutput $aOut -RedirectStandardError $aErr
  Start-Sleep -Milliseconds 500
  $sw = [System.Diagnostics.Stopwatch]::StartNew()
  $b = Start-Process -FilePath $psql -ArgumentList ($common + $bSql) -PassThru -NoNewWindow `
       -RedirectStandardOutput $bOut -RedirectStandardError $bErr
  $b.WaitForExit()
  $sw.Stop()
  $a.WaitForExit()

  $aErrText = @(Get-Content $aErr -ErrorAction SilentlyContinue | Where-Object { $_ -notmatch '^$' })
  $bErrText = @(Get-Content $bErr -ErrorAction SilentlyContinue | Where-Object { $_ -notmatch '^$' })
  if ($aErrText.Count -gt 0 -or $bErrText.Count -gt 0) {
    Write-Host 'BL027_CONCURRENCY_FAIL psql stderr:'
    $aErrText + $bErrText | ForEach-Object { Write-Host $_ }
    exit 1
  }
  $aLines = @(Get-Content $aOut | Where-Object { $_ -match '^\d+$' })
  $bLines = @(Get-Content $bOut | Where-Object { $_ -match '^\d+$' })
  if ($aLines.Count -lt 1 -or $bLines.Count -lt 1) {
    Write-Host 'BL027_CONCURRENCY_FAIL could not parse sequence output'
    Get-Content $aOut, $bOut -ErrorAction SilentlyContinue | ForEach-Object { Write-Host $_ }
    exit 1
  }
  $seqA = [long]$aLines[-1]
  $seqB = [long]$bLines[-1]
  $blockedMs = [int]$sw.ElapsedMilliseconds
  Write-Host ("BL027_CONCURRENCY seq_a=$seqA seq_b=$seqB blocked_ms=$blockedMs hold_s=$HoldSeconds")
  if ($seqB -ne ($seqA + 1)) {
    Write-Host 'BL027_CONCURRENCY_FAIL sequence was not serialized'
    exit 1
  }
  if ($blockedMs -lt (($HoldSeconds * 1000) - 700)) {
    Write-Host 'BL027_CONCURRENCY_FAIL B did not block on the row lock'
    exit 1
  }
  Write-Host 'BL027_CONCURRENCY_OK'
}
finally {
  Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
