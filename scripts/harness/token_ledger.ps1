# token_ledger.ps1 -- read-only token ledger summarizer (T-048/T-052)
# Parses TASKS.md section 4.5 rows, skips UNKNOWN, and prints totals + metric comparison vs 4.6 baseline.
# Read-only: never writes files. Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\token_ledger.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$TasksPath = Join-Path $root 'TASKS.md'
if (-not (Test-Path $TasksPath)) { Write-Error "TASKS.md not found: $TasksPath"; exit 2 }

$lines = [IO.File]::ReadAllLines((Resolve-Path $TasksPath))
$inLedger = $false
$rows = @()
foreach ($line in $lines) {
  if ($line -match '^##\s+4\.5') { $inLedger = $true; continue }
  if ($inLedger -and $line -match '^##\s+') { break }
  if ($inLedger -and $line -match '^\|(.+)\|$') {
    $cells = @($matches[1] -split '\|' | ForEach-Object { $_.Trim() })
    if ($cells.Count -lt 8) { continue }
    $task = $cells[0]; $session = $cells[1]; $cache = $cells[4]; $unc = $cells[5]; $out = $cells[6]; $ev = $cells[7]
    if ($task -eq '任务' -or $task -match '^[-:]+$' -or $cache -eq 'cacheRead') { continue }
    if ($cache -match '^[\d,]+$' -and $unc -match '^[\d,]+$' -and $out -match '^[\d,]+$') {
      $rows += [pscustomobject]@{Task=$task; Session=$session; Cache=[int64](($cache -replace ',','')); Uncache=[int64](($unc -replace ',','')); Output=[int64](($out -replace ',','')); Evidence=$ev}
    } else {
      $rows += [pscustomobject]@{Task=$task; Session=$session; Cache=-1; Uncache=-1; Output=-1; Evidence=$ev}
    }
  }
}
$num = @($rows | Where-Object { $_.Output -ge 0 })
$unk = @($rows | Where-Object { $_.Output -lt 0 })

Write-Host "== LEDGER ROWS =="
foreach ($r in $rows) {
  if ($r.Output -ge 0) { Write-Host ("{0} | cache={1} uncached={2} output={3} | {4}" -f $r.Task, $r.Cache, $r.Uncache, $r.Output, $r.Evidence) }
  else { Write-Host ("{0} | UNKNOWN (not counted) | {1}" -f $r.Task, $r.Evidence) }
}
Write-Host "== TOTALS (numeric rows only) =="
if ($num.Count -gt 0) {
  Write-Host ("rows={0}; cache={1}; uncached={2}; output={3}" -f $num.Count, ($num|Measure-Object Cache -Sum).Sum, ($num|Measure-Object Uncache -Sum).Sum, ($num|Measure-Object Output -Sum).Sum)
} else { Write-Host "no numeric rows" }
Write-Host ("unknown rows={0}" -f $unk.Count)
Write-Host "== BASELINE (2026-10-31, VERIFIED) =="
Write-Host "output=1243401 uncached=3304997 cacheRead=148183552 ; M1=60.8% M2=196236 M3=200492 M4=5 M5=47823"
exit 0
