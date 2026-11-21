# run_all_checks.ps1 - full local verification suite (A1). No dependencies, no Docker.
[CmdletBinding()]
param(
  [switch]$WithModel,   # include -Action n7 (real model calls; needs model.env)
  [switch]$KeepEvidence
)
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repo
$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { Write-Host 'FAIL: python not found'; exit 1 }
$results = New-Object System.Collections.Generic.List[object]
function Run-Step([string]$name, [scriptblock]$block) {
  Write-Host ("=== " + $name + " ===")
  & $block
  $code = $LASTEXITCODE
  if ($null -eq $code) { $code = 0 }
  $script:results.Add([pscustomobject]@{ step = $name; exit = $code })
  Write-Host ("--- " + $name + " exit=" + $code)
}
Run-Step 'precommit' { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'scripts\harness\precommit_check.ps1') *> $null }
Run-Step 'unit-tests' { & $py.Source -m unittest discover -s (Join-Path $repo 'tests\unit') -q }
foreach ($a in @('migrate','constraints','bench','dq','cli','n5','n6','n8')) {
  Run-Step ("harness-" + $a) { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'scripts\harness\pg_local_acceptance.ps1') -Action $a *> $null }
  Run-Step ("cleanup-" + $a) { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'scripts\harness\pg_local_acceptance.ps1') -Action cleanup *> $null }
}
if ($WithModel) {
  Run-Step 'harness-n7' { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'scripts\harness\pg_local_acceptance.ps1') -Action n7 *> $null }
}
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'scripts\harness\pg_local_acceptance.ps1') -Action cleanup *> $null
$failed = $results | Where-Object { $_.exit -ne 0 }
$results | Format-Table -AutoSize | Out-String | Write-Host
if ($failed) { Write-Host ("RUN_ALL_FAILED steps=" + $failed.Count); $results | ConvertTo-Json | Set-Content (Join-Path $repo 'artifacts\evidence\RUN_ALL_LAST.json') -Encoding UTF8; exit 1 }
Write-Host 'RUN_ALL_OK'
