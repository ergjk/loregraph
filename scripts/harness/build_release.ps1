# build_release.ps1 - offline release package (T-082). No dependencies.
[CmdletBinding()]
param(
  [string]$Version = '0.1.0',
  [string]$OutDir = 'artifacts/releases'
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repo
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$stage = Join-Path $env:TEMP ("loregraph-release-" + $stamp)
New-Item -ItemType Directory -Force -Path $stage | Out-Null
$includeDirs = @('src','migrations','scripts','tests','docs')
$includeFiles = @('README.md','DECISIONS.md','TASKS.md','PROJECT_STATE.md','FILE_MAP.md','BACKLOG.md')
$exclude = @('*.bak','__pycache__','*.pyc','.git')
foreach ($d in $includeDirs) { if (Test-Path $d) { Copy-Item -Recurse -Path $d -Destination (Join-Path $stage $d) -Force } }
foreach ($f in $includeFiles) { if (Test-Path $f) { Copy-Item -Path $f -Destination $stage -Force } }
Get-ChildItem -Path $stage -Recurse -Include '*.bak','*.pyc' -File -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
Get-ChildItem -Path $stage -Recurse -Directory -Filter '__pycache__' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$zip = Join-Path $OutDir ("loregraph-v" + $Version + "-" + $stamp + ".zip")
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip -CompressionLevel Optimal
$hash = (Get-FileHash $zip -Algorithm SHA256).Hash
$size = (Get-Item $zip).Length
$note = Join-Path $OutDir 'RELEASE_NOTES.md'
@(
  "# LoreGraph release v$Version ($stamp)",
  "",
  "- Package: $(Split-Path $zip -Leaf)",
  "- SHA256: $hash",
  "- Size: $size bytes",
  "- Scope: source, migrations, scripts, tests, docs; no data/keys/original texts.",
  "- AI-generated content notice applies (see README)."
) | Set-Content -Path $note -Encoding UTF8
Remove-Item -Recurse -Force $stage
Write-Host ("BUILD_RELEASE_OK zip=" + $zip + " sha256=" + $hash + " bytes=" + $size)
