# ready_set_check.ps1 -- lightweight ready-set checker (read-only)
# Source: TASKS.md section 4.3 depends_on table + task statuses in main tables
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\ready_set_check.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$TasksPath = Join-Path $root 'TASKS.md'
if (-not (Test-Path $TasksPath)) { Write-Error "TASKS.md not found: $TasksPath"; exit 2 }

$lines = [IO.File]::ReadAllLines((Resolve-Path $TasksPath))
$status = @{}
$depTable = @{}
$inDepSection = $false

foreach ($line in $lines) {
  $m = [regex]::Match($line, '^\|\s*(T-\d{3})\s*\|(.*)$')
  if ($m.Success) {
    $id = $m.Groups[1].Value
    $s = [regex]::Match($m.Groups[2].Value, '`(DONE|ACCEPTED|TODO|WAITING|IN_PROGRESS|BLOCKED)')
    if ($s.Success) { $status[$id] = $s.Groups[1].Value }
  }
  if ($line -match '^##\s+4\.3') { $inDepSection = $true; continue }
  if ($inDepSection -and $line -match '^##\s+') { break }
  if ($inDepSection -and $line -match '^\|\s*(T-\d{3})\s*\|\s*([^|]*)\|') {
    $id = $matches[1]; $raw = $matches[2].Trim()
    $ids = @()
    foreach ($mm in [regex]::Matches($raw, 'T-\d{3}')) { $ids += $mm.Value }
    $depTable[$id] = $ids
  }
}

$terminal = @('DONE','ACCEPTED')
$ready = @(); $blocked = @(); $unknown = @()
foreach ($id in ($depTable.Keys | Sort-Object)) {
  $st = 'UNKNOWN'
  if ($status.ContainsKey($id)) { $st = $status[$id] }
  if ($terminal -contains $st) { continue }
  $deps = @($depTable[$id])
  $unmet = @($deps | Where-Object { -not $status.ContainsKey($_) -or ($terminal -notcontains $status[$_]) })
  $missing = @($deps | Where-Object { -not $status.ContainsKey($_) })
  if ($unmet.Count -eq 0) { $ready += $id }
  elseif ($missing.Count -gt 0) { $unknown += ("{0} (missing: {1})" -f $id, ($missing -join ',')) }
  else { $blocked += ("{0} (waiting: {1})" -f $id, ($unmet -join ',')) }
}

Write-Host "== READY (deps done) =="
if ($ready.Count) { $ready | ForEach-Object { Write-Host "  $_" } } else { Write-Host "  (none)" }
Write-Host "== BLOCKED-BY-DEPS =="
if ($blocked.Count) { $blocked | ForEach-Object { Write-Host "  $_" } } else { Write-Host "  (none)" }
Write-Host "== UNKNOWN-DEP (not in TASKS table) =="
if ($unknown.Count) { $unknown | ForEach-Object { Write-Host "  $_" } } else { Write-Host "  (none)" }
Write-Host "== SUMMARY =="
Write-Host ("tasks parsed: {0}; ready: {1}; blocked: {2}; unknown: {3}" -f $depTable.Count, $ready.Count, $blocked.Count, $unknown.Count)
exit 0
