param(
    [string]$SourceDb = 'lg_p1_align',
    [string]$TargetDb = 'lg_restore_auto',
    [string]$PgBin = 'C:\Program Files\PostgreSQL\18\bin',
    [int]$Port = 55432,
    [string]$User = 'loregraph'
)
$ErrorActionPreference = 'Continue'
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$pgDump = Join-Path $PgBin 'pg_dump.exe'
$pgRestore = Join-Path $PgBin 'pg_restore.exe'
$createdb = Join-Path $PgBin 'createdb.exe'
$dropdb = Join-Path $PgBin 'dropdb.exe'
$psql = Join-Path $PgBin 'psql.exe'
$dump = Join-Path $env:TEMP ("lg-restore-" + [guid]::NewGuid().ToString('N') + '.dump')
$sql = Join-Path $env:TEMP ("lg-restore-" + [guid]::NewGuid().ToString('N') + '.sql')

function Invoke-Scalar([string]$db, [string]$query) {
    $out = & $psql -h 127.0.0.1 -p $Port -U $User -d $db -t -A -v ON_ERROR_STOP=1 -c $query 2>&1
    if ($LASTEXITCODE -ne 0) { throw "psql failed on $db`: $query`n$out" }
    return ($out | Out-String).Trim()
}

$tables = @(
    'source.novel', 'source.document', 'source.source_version', 'source.chapter',
    'source.chapter_version', 'source.span', 'source.version_alignment',
    'evidence.evidence', 'knowledge.assertion', 'knowledge.evidence_assertion_link',
    'governance.change_request', 'governance.change_review', 'governance.change_set'
)
$parts = foreach ($t in $tables) {
    "(SELECT coalesce(md5(string_agg(row_to_json(x)::text, E'\n' ORDER BY row_to_json(x)::text)), '<empty>') FROM $t x)"
}
$hashSql = "SELECT md5(concat_ws('|', " + ($parts -join ', ') + "));"
$countSql = "SELECT concat_ws(',', (SELECT count(*) FROM source.document), (SELECT count(*) FROM source.source_version), (SELECT count(*) FROM source.span), (SELECT count(*) FROM evidence.evidence), (SELECT count(*) FROM knowledge.assertion), (SELECT count(*) FROM source.version_alignment), (SELECT count(*) FROM governance.change_set));"

try {
    & $pgDump -h 127.0.0.1 -p $Port -U $User -Fc -f $dump $SourceDb 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "pg_dump failed" }
    & $dropdb -h 127.0.0.1 -p $Port -U $User --if-exists --force $TargetDb 2>&1 | Out-Null
    & $createdb -h 127.0.0.1 -p $Port -U $User $TargetDb 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "createdb failed" }
    & $pgRestore -h 127.0.0.1 -p $Port -U $User --no-owner --no-privileges -d $TargetDb $dump 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "pg_restore failed" }

    $srcHash = Invoke-Scalar $SourceDb $hashSql
    $dstHash = Invoke-Scalar $TargetDb $hashSql
    $srcCounts = Invoke-Scalar $SourceDb $countSql
    $dstCounts = Invoke-Scalar $TargetDb $countSql
    $srcSeq = Invoke-Scalar $SourceDb "SELECT last_seq FROM governance.change_sequence WHERE singleton;"
    $dstSeq = Invoke-Scalar $TargetDb "SELECT last_seq FROM governance.change_sequence WHERE singleton;"
    $srcMeta = Invoke-Scalar $SourceDb "SELECT count(*) FROM pg_constraint c JOIN pg_namespace n ON n.oid=c.connamespace WHERE n.nspname IN ('source','evidence','knowledge','governance','contract');"
    $dstMeta = Invoke-Scalar $TargetDb "SELECT count(*) FROM pg_constraint c JOIN pg_namespace n ON n.oid=c.connamespace WHERE n.nspname IN ('source','evidence','knowledge','governance','contract');"
    $srcTrg = Invoke-Scalar $SourceDb "SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE NOT t.tgisinternal AND n.nspname IN ('source','evidence','knowledge','governance','contract');"
    $dstTrg = Invoke-Scalar $TargetDb "SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE NOT t.tgisinternal AND n.nspname IN ('source','evidence','knowledge','governance','contract');"

    "source_hash=$srcHash"
    "target_hash=$dstHash"
    "source_counts=$srcCounts"
    "target_counts=$dstCounts"
    "source_seq=$srcSeq target_seq=$dstSeq"
    "source_constraints=$srcMeta target_constraints=$dstMeta"
    "source_triggers=$srcTrg target_triggers=$dstTrg"
    if ($srcHash -ne $dstHash -or $srcCounts -ne $dstCounts -or $srcSeq -ne $dstSeq -or $srcMeta -ne $dstMeta -or $srcTrg -ne $dstTrg) {
        throw "restore verification mismatch"
    }
    "RESTORE_VERIFY_OK source=$SourceDb target=$TargetDb"
}
finally {
    & $dropdb -h 127.0.0.1 -p $Port -U $User --if-exists --force $TargetDb 2>&1 | Out-Null
    Remove-Item -Force $dump -ErrorAction SilentlyContinue
    Remove-Item -Force $sql -ErrorAction SilentlyContinue
}

