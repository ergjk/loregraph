$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repo
$python = (Get-Command python).Source
$log = Join-Path $env:TEMP 'loregraph-contract-api.log'
$proc = $null

function Get-Json([string]$Path) {
    return Invoke-RestMethod -Uri "http://127.0.0.1:8791$Path" -TimeoutSec 10
}
function Get-Status([string]$Path, [string]$Method = 'GET') {
    try {
        Invoke-WebRequest -Uri "http://127.0.0.1:8791$Path" -Method $Method -TimeoutSec 10 | Out-Null
        return 200
    } catch {
        return [int]$_.Exception.Response.StatusCode
    }
}

try {
    $proc = Start-Process -FilePath $python -ArgumentList 'src\loregraph\contract_api.py','--database','lg_p1_align' `
        -PassThru -RedirectStandardError $log -RedirectStandardOutput ($log + '.out')
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 300
        try { $health = Get-Json '/health'; $ready = $true; break } catch { }
    }
    if (-not $ready) { throw "API did not start: $(Get-Content $log -Tail 5 -ErrorAction SilentlyContinue)" }
    if ($health.contract_version -ne '1.0.0') { throw "unexpected contract version: $($health.contract_version)" }
    if (-not $health.schema_version -or [int]$health.schema_version -lt 21) { throw "schema_version missing/stale: $($health.schema_version)" }
    if ($health.token_required) { throw 'health token_required should be false without --token' }
    if ((Get-Status '/changes?since=999999999999999999999') -ne 400) { throw 'huge since must be 400' }
    $healthResponse = Invoke-WebRequest -Uri 'http://127.0.0.1:8791/health' -TimeoutSec 10
    if ($healthResponse.Headers['X-Content-Type-Options'] -ne 'nosniff') { throw 'missing nosniff' }
    if ($healthResponse.Headers['Referrer-Policy'] -ne 'no-referrer') { throw 'missing referrer policy' }

    $coverage = Get-Json '/coverage'
    if (-not $coverage.supported -or -not $coverage.unsupported) { throw "coverage manifest missing" }
    $expectedSupported = @('Work','Document','SourceVersion','Chapter','Span','Evidence','Entity','Assertion','Alignment','Interpretation','ExtractionRun','ChangeRequest','ChangeSet') | Sort-Object
    $expectedUnsupported = @('Collection','Event','ChangeCursor') | Sort-Object
    if (Compare-Object ($coverage.supported | Sort-Object) $expectedSupported) { throw "supported list mismatch" }
    if (Compare-Object ($coverage.unsupported.PSObject.Properties.Name | Sort-Object) $expectedUnsupported) { throw "unsupported list mismatch" }
    if ($coverage.supported -notcontains 'Assertion') { throw 'Assertion must be supported' }
    if ($coverage.supported -notcontains 'ChangeRequest') { throw "ChangeRequest must be supported" }
    if ((Get-Status '/objects?type=ChangeRequest') -ne 200) { throw "ChangeRequest endpoint must be 200" }
    if ($coverage.supported -notcontains 'Interpretation') { throw "Interpretation must be supported" }
    if ((Get-Status '/objects?type=Interpretation') -ne 200) { throw "Interpretation endpoint must be 200" }
    if ((Get-Status '/objects?type=Assertion') -ne 200) { throw 'supported type Assertion must be 200' }
    if ((Get-Status '/objects?type=Event') -ne 501) { throw 'unsupported type Event must be 501' }
    if ((Get-Status '/objects?type=Entity') -ne 200) { throw 'supported type Entity must be 200' }
    if ((Get-Status '/objects?type=NoSuchType') -ne 400) { throw "unknown type must be 400" }

    $schema = Get-Json '/schema'
    if (-not $schema.'$defs'.Envelope -or -not $schema.'$defs'.Assertion) { throw "schema endpoint mismatch" }

    $review = Get-Json '/review/entities?limit=2'
    if ($review.total -ne 4 -or $review.queued -ne 4 -or $review.rows.Count -ne 2) { throw "entity review endpoint mismatch" }
try {
    $work = (& psql -h 127.0.0.1 -p 55432 -U loregraph -d lg_p1_align -At -c "SELECT contract_id FROM source.novel WHERE contract_id IS NOT NULL LIMIT 1").Trim()
    if ($work -notlike 'wrk_*') { throw "candidate fixture missing work" }
    & psql -h 127.0.0.1 -p 55432 -U loregraph -d lg_p1_align -q -c "DELETE FROM knowledge.entity WHERE canonical_name IN ('Candidate Alpha','Candidate Beta'); INSERT INTO knowledge.entity(type,canonical_name,status,work_id) SELECT 'person','Candidate Alpha','candidate',contract_id FROM source.novel WHERE contract_id IS NOT NULL LIMIT 1; INSERT INTO knowledge.entity(type,canonical_name,status,work_id) SELECT 'place','Candidate Beta','candidate',contract_id FROM source.novel WHERE contract_id IS NOT NULL LIMIT 1;" | Out-Null
    $candidates = Get-Json '/review/entity-candidates?limit=1'
    if ($candidates.total -lt 2 -or $candidates.returned -ne 1 -or -not $candidates.has_more) { throw "entity candidates first page mismatch" }
    if ($candidates.rows[0].work_id -notlike 'wrk_*' -or -not $candidates.rows[0].canonical_name) { throw "entity candidate row missing work/name" }
    $candidates2 = Get-Json '/review/entity-candidates?limit=1&offset=1'
    if ($candidates2.returned -lt 1 -or $candidates2.has_more) { throw "entity candidates second page mismatch" }
    if ((Get-Status '/review/entity-candidates?limit=0') -ne 400) { throw "entity candidates limit=0 must be 400" }
    $byWork = Get-Json "/review/entity-candidates?limit=500&work_id=$work"
    if ($byWork.total -lt 2 -or $byWork.work_id -ne $work) { throw "entity candidates work filter mismatch" }
    foreach ($row in $byWork.rows) { if ($row.work_id -ne $work) { throw "entity candidates work filter leaked" } }
} finally {
    & psql -h 127.0.0.1 -p 55432 -U loregraph -d lg_p1_align -q -c "DELETE FROM knowledge.entity WHERE canonical_name IN ('Candidate Alpha','Candidate Beta');" | Out-Null
}
    if (-not $review.has_more -or $review.offset -ne 0) { throw "entity review first page must report more" }
    $page2 = Get-Json '/review/entities?limit=2&offset=2'
    if ($page2.rows.Count -ne 2 -or $page2.has_more) { throw "entity review second page mismatch" }
    $page3 = Get-Json '/review/entities?limit=2&offset=3'
    if ($page3.rows.Count -ne 1 -or $page3.has_more) { throw "entity review tail page mismatch" }
    if ((Get-Status '/review/entities?limit=0') -ne 400) { throw "review limit=0 must be 400" }
    if ((Get-Status '/review/entities?offset=-1') -ne 400) { throw "review offset=-1 must be 400" }
    if ((Get-Status '/review/entities?offset=abc') -ne 400) { throw "review offset=abc must be 400" }
if ($review.rows[0].work_ids.Count -lt 1 -or $review.rows[0].work_ids[0] -notlike 'wrk_*') { throw 'entity review work_ids must use contract IDs' }
if ($review.reason_names -notcontains 'object_literal_empty') { throw 'entity review must advertise object_literal_empty' }
if ($review.reason_names -notcontains 'object_event_unsupported') { throw 'entity review must advertise object_event_unsupported' }
$entityReason = $review.rows[0].reasons[0]
$byEntityReason = Get-Json ("/review/entities?reason=" + $entityReason)
if ($byEntityReason.queued -lt 1) { throw "entity reason filter must find $entityReason rows" }
$noEntityReason = Get-Json '/review/entities?reason=nonexistent_reason'
if ($noEntityReason.queued -ne 0) { throw 'entity reason filter must return 0 for unknown reason' }
$entityWork = $review.rows[0].work_ids[0]
$byEntityWork = Get-Json ("/review/entities?work_id=" + $entityWork)
if ($byEntityWork.queued -lt 1) { throw "entity work filter must find rows for $entityWork" }
$noEntityWork = Get-Json '/review/entities?work_id=wrk_nonexistent'
if ($noEntityWork.queued -ne 0) { throw 'entity work filter must return 0 for unknown work' }
$byReason = Get-Json '/review/assertions?reason=subject_missing'
if ($byReason.queued -lt 1) { throw "assertion reason filter must find subject_missing rows" }
if ($byReason.reason_names -notcontains 'object_event_unsupported') { throw 'assertion review must advertise object_event_unsupported' }
$none = Get-Json '/review/assertions?reason=nonexistent_reason'
if ($none.queued -ne 0) { throw "assertion reason filter must return 0 for unknown reason" }
$workId = $review.rows[0].work_ids[0]
$byWork = Get-Json ("/review/assertions?work_id=" + $workId)
if ($byWork.queued -lt 1) { throw "assertion work filter must find rows for $workId" }
$noWork = Get-Json '/review/assertions?work_id=wrk_nonexistent'
if ($noWork.queued -ne 0) { throw "assertion work filter must return 0 for unknown work" }
    if ((Get-Status '/quality?max_warnings=abc') -ne 400) { throw "bad max_warnings must be 400" }

    $quality = Get-Json '/quality'
    if ($quality.metrics.assertions_total -ne 4 -or $quality.critical.Count -ne 0) { throw "quality endpoint mismatch" }
    $qWarn = Get-Json '/quality?max_warnings=1'
    if ($qWarn.gate_ok -ne $false -or $qWarn.gate_exit -ne 1) { throw "quality gate mismatch" }
    $qOk = Get-Json '/quality?max_warnings=3'
    if ($qOk.gate_ok -ne $true -or $qOk.gate_exit -ne 0) { throw "quality gate mismatch" }

    $ready = Get-Json '/readiness'
    if ($ready.assertions_total -ne 4 -or $ready.exportable -ne 0) { throw "readiness mismatch" }
    if (-not $ready.blocked -or -not $ready.reasons) { throw "readiness blockers missing" }

    $work = Get-Json '/objects?type=Work'
    if ($work.items.Count -ne 1 -or $work.next_cursor -ne $null) { throw "Work filter failed" }

    $seen = @()
    $cursor = $null
    $pages = 0
    do {
        $path = '/objects?type=Evidence&limit=3'
        if ($cursor) { $path += '&cursor=' + [uri]::EscapeDataString($cursor) }
        $page = Get-Json $path
        $seen += @($page.items | ForEach-Object { $_.object.id })
        $cursor = $page.next_cursor
        $pages++
        if ($pages -gt 5) { throw "pagination did not terminate" }
    } while ($cursor)
    if ($pages -ne 3 -or $seen.Count -ne 8) { throw "pagination count pages=$pages objects=$($seen.Count)" }
    if (($seen | Sort-Object -Unique).Count -ne 8) { throw "duplicate object across pages" }
$multi = Get-Json '/objects?type=Evidence,Span&limit=200'
if (($multi.items | Where-Object { $_.object_type -notin @('Evidence','Span') }).Count -ne 0) { throw 'multi-type filter returned unexpected types' }
if ($multi.items.Count -ne 16) { throw "multi-type filter expected 16 items" }

    $one = Get-Json ('/objects/' + [uri]::EscapeDataString($seen[0]))
    if ($one.item.object.id -ne $seen[0]) { throw "object lookup mismatch" }
    if ((Get-Status '/objects/evd_missing') -ne 404) { throw "missing object should be 404" }
    if ((Get-Status '/objects?limit=0') -ne 400) { throw "limit=0 should be 400" }
    if ((Get-Status '/objects?cursor=!!!') -ne 400) { throw "bad cursor should be 400" }
    if ((Get-Status '/objects' 'POST') -ne 405) { throw "POST should be 405" }

    $changes = Get-Json '/changes?since=0&limit=5'
    if ($changes.changes.Count -ne 2) { throw "expected 2 changes, got $($changes.changes.Count)" }

    $review = Get-Json '/review/assertions?limit=2'
    if ($review.total -ne 4 -or $review.queued -lt 1) { throw "unexpected assertion review: $($review.total)/$($review.queued)" }
    if ($review.rows.Count -gt 2) { throw 'assertion review limit ignored' }
    if ($review.rows[0].reasons.Count -lt 1) { throw 'assertion review missing reasons' }
if ($review.rows[0].work_ids.Count -lt 1 -or $review.rows[0].work_ids[0] -notlike 'wrk_*') { throw 'assertion review work_ids must use contract IDs' }
    $metrics = Get-Json '/metrics'
    if ($metrics.requests_total -lt 5) { throw "metrics requests_total too low: $($metrics.requests_total)" }
    if (-not $metrics.by_status.'200') { throw "metrics missing 200 status" }
    if (-not $metrics.by_path.'/health') { throw "metrics missing /health path" }
if (-not $metrics.by_path.'/objects/:id') { throw "metrics should normalize object detail paths" }

    Write-Output ("P2_API_OK objects=8 pages=3 changes=2 contract={0}" -f $health.contract_version)
    exit 0
} catch {
    Write-Output "P2_API_FAIL: $($_.Exception.Message)"
    if (Test-Path $log) { Get-Content $log -Tail 20 }
    exit 1
} finally {
    if ($proc -and -not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
    Remove-Item $log, ($log + '.out') -Force -ErrorAction SilentlyContinue
}
