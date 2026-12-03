# precommit_check.ps1 - pre-commit consistency/security checks (T-083). No dependencies.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repo
$fail = 0
function Check([string]$name, [bool]$ok, [string]$detail) {
  $tag = if ($ok) { 'OK  ' } else { 'FAIL' }
  Write-Host ("[{0}] {1} {2}" -f $tag, $name, $detail)
  if (-not $ok) { $script:fail++ }
}
# 1) registered vs disk counts
$registered = (Select-String -Path FILE_MAP.md -Pattern '^\| \d+ \|' | Measure-Object).Count
$disk = (Get-ChildItem -Recurse -File -Force | Where-Object { $_.FullName -notmatch '\\\.git(\\|$)' -and $_.FullName -notmatch '__pycache__' -and $_.Extension -ne '.pyc' -and $_.Name -ne 'PROJECT_STATE.md.bak' -and $_.Name -notlike 'HANDOFF-*' }).Count
Check 'file-count' (($disk - $registered) -eq 7) "registered=$registered disk=$disk (expect disk-registered=7 unregistered TECH-AUDIT)"
# 2) AI declaration in key docs
$declFiles = @('README.md','PROJECT_STATE.md','DECISIONS.md','TASKS.md','FILE_MAP.md')
$missing = @(); foreach ($f in $declFiles) { if (-not ((Get-Content $f -Raw -ErrorAction SilentlyContinue) -match 'AI 生成声明')) { $missing += $f } }
Check 'ai-declaration' ($missing.Count -eq 0) ("missing=" + ($missing -join ','))
# 3) secret scan via release_check (exit code); --no-write keeps the tracked
# RELEASE_CHECK.json snapshot stable so precommit does not dirty the worktree.
python src/loregraph/release_check.py --no-write *> $null
Check 'secret/remote scan' ($LASTEXITCODE -eq 0) "release_check exit=$LASTEXITCODE"
# 4) python syntax
python -m compileall -q src *> $null
Check 'python syntax' ($LASTEXITCODE -eq 0) "compileall exit=$LASTEXITCODE"
# 5) git status info (non-blocking)
$dirty = (git status --porcelain=v1 | Measure-Object -Line).Lines
Write-Host ("[INFO] git dirty entries: " + $dirty)
if ($fail -gt 0) { Write-Host ("PRECOMMIT_FAILED checks=$fail"); exit 1 }
Write-Host 'PRECOMMIT_OK'
