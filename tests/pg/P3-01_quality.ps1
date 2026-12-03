$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repo
$python = (Get-Command python).Source

$raw = & $python 'src\loregraph\quality_scan.py' '--database' 'lg_p1_20261203' '--json'
if ($LASTEXITCODE -ne 0) { throw "quality scan failed exit=$LASTEXITCODE" }
$report = $raw | ConvertFrom-Json
if (-not $report.ok) { throw "report not ok: $($report.critical -join '; ')" }
if ($report.metrics.assertions_total -ne 81) { throw "unexpected assertions: $($report.metrics.assertions_total)" }
if ($report.metrics.orphan_assertions -ne 77) { throw "unexpected orphans: $($report.metrics.orphan_assertions)" }
if ($report.warnings.Count -ne 4) { throw "unexpected warnings: $($report.warnings -join '; ')" }
if ($report.metrics.assertions_subject_unresolved -ne 81) { throw "unexpected subject unresolved: $($report.metrics.assertions_subject_unresolved)" }
if ($report.metrics.assertions_object_unresolved -ne 40) { throw "unexpected object unresolved: $($report.metrics.assertions_object_unresolved)" }
if ($report.work_summary.Count -ne 2) { throw "unexpected works: $($report.work_summary.Count)" }
if ($report.metrics.evidence_invalid -ne 0) { throw "unexpected invalid evidence" }

& $python 'src\loregraph\quality_scan.py' '--database' 'lg_p1_20261203' '--strict' | Out-Null
$strictExit = $LASTEXITCODE
if ($strictExit -ne 1) { throw "strict mode should exit 1 on warnings, got $strictExit" }

Write-Output ("P3_QUALITY_OK assertions={0} orphans={1} warnings={2} strict_exit={3}" -f `
    $report.metrics.assertions_total, $report.metrics.orphan_assertions, $report.warnings.Count, $strictExit)
exit 0
