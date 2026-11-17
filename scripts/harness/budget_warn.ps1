# budget_warn.ps1 -- lightweight token budget warning (read-only)
# v2 (2026-10-31): PHASE-LEVEL aggregation per CONSULT-02 ruling.
#   - phase budget = SUM of billed over ALL sessions attributed to that phase
#   - billed = uncachedInputTokens + outputTokens ; cacheRead reported separately (not in billed)
#   - attribution source = docs/operations/SESSION_PHASES.md (NOT file mtime)
#   - sessions with UNKNOWN phase are excluded from phase totals and reported separately
#   - each session counted once (dedup by directory name)
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\budget_warn.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$TasksPath = Join-Path $root 'TASKS.md'
$PhasesPath = Join-Path $root 'docs\operations\SESSION_PHASES.md'
if (-not (Test-Path $TasksPath)) { Write-Error "TASKS.md not found: $TasksPath"; exit 2 }
if (-not (Test-Path $PhasesPath)) { Write-Error "SESSION_PHASES.md not found: $PhasesPath"; exit 2 }

# ---------- 1) budgets from TASKS.md section 4.4 ----------
$lines = [IO.File]::ReadAllLines((Resolve-Path $TasksPath))
$budgets = @(); $inBudget = $false
foreach ($line in $lines) {
  if ($line -match '^##\s+4\.4') { $inBudget = $true; continue }
  if ($inBudget -and $line -match '^##\s+') { break }
  if ($inBudget -and $line -match '^\|\s*([^|]+?)\s*\|\s*([\d,]+)\s*\|\s*([\d.]+)%?\s*\|') {
    $budgets += [pscustomobject]@{ Name = $matches[1].Trim(); Budget = [int64](($matches[2] -replace ',','')); WarnPct = [double]$matches[3] }
  }
}

# ---------- 2) phase attribution from SESSION_PHASES.md section 2 ----------
$plines = [IO.File]::ReadAllLines((Resolve-Path $PhasesPath))
$phaseOf = @{}; $inPhase = $false; $dupWarn = @()
foreach ($line in $plines) {
  if ($line -match '^##\s+2\.') { $inPhase = $true; continue }
  if ($inPhase -and $line -match '^##\s+') { break }
  if (-not $inPhase) { continue }
  if ($line -match '^\|\s*`([0-9a-f]{8})`\s*\|[^|]*\|[^|]*\|[^|]*\|\s*\**([^|*]+?)\**\s*\|') {
    $id = $matches[1]; $ph = $matches[2].Trim()
    if ($ph -match '^N[0-9]') { $ph = ($ph -split '\s+')[0] }
    if ($phaseOf.ContainsKey($id)) { $dupWarn += $id } else { $phaseOf[$id] = $ph }
  }
}

# ---------- 3) token usage per session (project workspace only) ----------
$cacheRoot = Join-Path $env:DSH_HOME 'storages\session_projcache\sessions'
$sess = @{}
if (Test-Path $cacheRoot) {
  foreach ($f in Get-ChildItem $cacheRoot -Filter '*.json') {
    $id = ($f.BaseName -replace '^session-','')
    if ($id.Length -lt 8) { continue }
    $id8 = $id.Substring(0,8)
    if ($sess.ContainsKey($id8)) { continue }   # dedup
    try {
      $j = Get-Content -Raw -Encoding UTF8 $f.FullName | ConvertFrom-Json
      $t = $j.record.rows.tokenUsage.val.totals
      $sess[$id8] = [pscustomobject]@{
        Uncached = [int64]$t.uncachedInputTokens
        Output   = [int64]$t.outputTokens
        Cache    = [int64]$t.cacheReadTokens
      }
    } catch { $sess[$id8] = $null }
  }
}

# ---------- 4) aggregate ----------
$agg = @{}      # phase -> counters
$unknown = @()  # id8 + reason
$unlisted = @() # session present in cache but absent from attribution file
foreach ($id8 in $sess.Keys) {
  $s = $sess[$id8]
  if ($null -eq $s) { $unknown += "$id8 (unreadable projection)"; continue }
  if (-not $phaseOf.ContainsKey($id8)) { $unlisted += $id8; continue }
  $ph = $phaseOf[$id8]
  if ($ph -notmatch '^N[0-9]') { $unknown += ("{0} ({1})" -f $id8, $ph); continue }
  if (-not $agg.ContainsKey($ph)) { $agg[$ph] = [pscustomobject]@{Sessions=0;Uncached=[int64]0;Output=[int64]0;Cache=[int64]0} }
  $a = $agg[$ph]
  $a.Sessions++; $a.Uncached += $s.Uncached; $a.Output += $s.Output; $a.Cache += $s.Cache
}
foreach ($id8 in $phaseOf.Keys) { if (-not $sess.ContainsKey($id8)) { $unknown += "$id8 (no projection)" } }

# ---------- 5) report ----------
Write-Host "== SESSION-LEVEL (legacy single-session view, NOT the phase budget) =="
$latest = Get-ChildItem $cacheRoot -Filter '*.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latest) {
  $id = ($latest.BaseName -replace '^session-','')
  $s = $sess[$id.Substring(0,8)]
  if ($s) {
    $billedS = $s.Uncached + $s.Output
    Write-Host ("session {0}: billed={1} (uncached={2} + output={3}) cacheRead={4}" -f $id.Substring(0,8), $billedS, $s.Uncached, $s.Output, $s.Cache)
  }
}

Write-Host "== PHASE-LEVEL (authoritative, SESSION_PHASES.md) =="
$allPlan = 0
foreach ($ph in ($agg.Keys | Sort-Object)) {
  $a = $agg[$ph]
  $billed = $a.Uncached + $a.Output
  $allPlan += $billed
  $tot = $s.Sessions
  Write-Host ("{0}: sessions={1} billed={2} (uncached={3} + output={4}) cacheRead={5}" -f $ph, $a.Sessions, $billed, $a.Uncached, $a.Output, $a.Cache)
  foreach ($b in $budgets) {
    if ($b.Name -match $ph) {
      $ratio = [math]::Round(100.0 * $billed / $b.Budget, 1)
      $lbl = 'OK'; if ($ratio -ge $b.WarnPct) { $lbl = 'WARN' }
      Write-Host ("  budget[{0}] {1} of {2} -> {3}% (warn {4}%) {5}" -f $b.Name, $billed, $b.Budget, $ratio, $b.WarnPct, $lbl)
    }
  }
}
Write-Host "== UNKNOWN (excluded from phase totals, not dropped) =="
$unkBilled = 0; $unkCache = 0
foreach ($u in $unknown) {
  $i8 = ($u -split ' ')[0]
  if ($sess.ContainsKey($i8) -and $sess[$i8]) { $unkBilled += $sess[$i8].Uncached + $sess[$i8].Output; $unkCache += $sess[$i8].Cache }
  Write-Host "  $u"
}
foreach ($u in $unlisted) {
  Write-Host "  $u (present in cache, absent from SESSION_PHASES.md -> UNKNOWN)"
  if ($sess[$u]) { $unkBilled += $sess[$u].Uncached + $sess[$u].Output; $unkCache += $sess[$u].Cache }
}
Write-Host ("  UNKNOWN subtotal: billed={0} cacheRead={1}" -f $unkBilled, $unkCache)
if ($dupWarn.Count -gt 0) { Write-Host ("  WARNING duplicate attribution rows: {0}" -f (($dupWarn | Select-Object -Unique) -join ',')) }

Write-Host "== SUMMARY =="
$planned = $phaseOf.Count
$attributed = ($agg.Values | Measure-Object Sessions -Sum).Sum
Write-Host ("phase total billed={0}; cacheRead={1}; sessions attributed={2}/{3}" -f $allPlan, (($agg.Values | Measure-Object Cache -Sum).Sum), $attributed, ($sess.Count))
Write-Host ("NOTE: 2026-10-31 实测阶段总消耗约 4,599,873 billed (all sessions, incl. cross-phase) — see TOKEN_USAGE_AUDIT_20261031.md; phase totals here EXCLUDE cross-phase sessions (UNKNOWN).")
exit 0
