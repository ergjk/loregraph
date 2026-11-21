# pre-push checks (H2). Run before pushing; no dependencies.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Continue'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$fail = 0
function Step([string]$name, [scriptblock]$block) {
  & $block
  $code = $LASTEXITCODE
  if ($null -eq $code) { $code = 0 }
  $tag = if ($code -eq 0) { 'OK' } else { 'FAIL' }
  Write-Host ("[" + $tag + "] " + $name + " exit=" + $code)
  if ($code -ne 0) { $script:fail++ }
}
Step 'precommit' { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'precommit_check.ps1') *> $null }
Step 'unit-tests' { python -m unittest discover -s tests\unit -q *> $null }
Step 'git-clean' { git diff --quiet; git diff --cached --quiet }
$remote = (git remote -v | Select-Object -First 1)
Write-Host ("[INFO] remote: " + ($remote -join ' '))
if (-not $remote) { Write-Host '[INFO] no remote configured (offline)' }
if ($fail -gt 0) { Write-Host ("PREPUSH_FAILED checks=" + $fail); exit 1 }
Write-Host 'PREPUSH_OK'
