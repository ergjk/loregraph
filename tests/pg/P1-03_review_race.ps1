$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repo
$psql = (Get-Command psql).Source
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$db = 'lg_p1_align'
$tmp = Join-Path $env:TEMP 'loregraph-race'
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$a1Sql = Join-Path $tmp 'a1.sql'
$a2Sql = Join-Path $tmp 'a2.sql'
$b1Sql = Join-Path $tmp 'b1.sql'
$b2Sql = Join-Path $tmp 'b2.sql'
$outA = Join-Path $tmp 'a.out'
$errA = Join-Path $tmp 'a.err'
$bOut = Join-Path $tmp 'b.out'

function Invoke-Psql([string]$Sql) {
    & $psql -h 127.0.0.1 -p 55432 -U loregraph -d $db -v ON_ERROR_STOP=1 -t -A -c $Sql
}

$requestId = $null
try {
    # Reclaim rows left by earlier interrupted qa-seed runs so a failure cannot
    # permanently pollute the isolated acceptance database.
    Invoke-Psql "BEGIN; DELETE FROM governance.change_set WHERE request_id IN (SELECT request_id FROM governance.change_request WHERE submitted_by='qa-seed'); DELETE FROM governance.change_review WHERE request_id IN (SELECT request_id FROM governance.change_request WHERE submitted_by='qa-seed'); DELETE FROM governance.change_request WHERE submitted_by='qa-seed'; COMMIT;" | Out-Null

    # Seed one open change request without any embedded double quotes.
    $seed = @'
INSERT INTO governance.change_request(
  target_kind, target_id, operation, proposed, reason, submitted_by)
VALUES (
  'assertion', 'asr_race_review', 'correct',
  jsonb_build_object('op','replace_field','field','status','value','accepted'),
  'concurrent review race test', 'qa-seed')
RETURNING request_id;
'@
    $requestId = ((Invoke-Psql $seed) -split "`r?`n" | Where-Object { $_ -match '^[0-9a-f-]{36}$' } | Select-Object -First 1)
    if (-not $requestId) { throw 'failed to seed change request' }

    # A reviews, then holds the row lock during pg_sleep; B tries to reject.
    # The sleep must be a separate statement AFTER review_change_request(); putting
    # pg_sleep in FROM would run the sleep first and let B win the race.
    Set-Content -LiteralPath $a1Sql -Encoding ASCII -Value "BEGIN; SELECT governance.review_change_request('$requestId','accept','qa-a'); SELECT pg_sleep(3); COMMIT;"
    Set-Content -LiteralPath $b1Sql -Encoding ASCII -Value "BEGIN; SELECT governance.review_change_request('$requestId','reject','qa-b'); COMMIT;"
    $a = Start-Process -FilePath $psql -PassThru -ArgumentList @('-h','127.0.0.1','-p','55432','-U','loregraph','-d',$db,'-v','ON_ERROR_STOP=1','-f',$a1Sql) -RedirectStandardOutput $outA -RedirectStandardError $errA
    $deadline = (Get-Date).AddSeconds(10)
    do {
        Start-Sleep -Milliseconds 100
        $active = (Invoke-Psql "SELECT count(*) FROM pg_stat_activity WHERE datname='$db' AND state='active' AND query LIKE '%pg_sleep(3)%' AND pid <> pg_backend_pid();").Trim()
    } until ($active -eq '1' -or (Get-Date) -gt $deadline)
    if ($active -ne '1') { throw 'A did not reach post-review sleep' }
    $bStart = Get-Date
    $bExit = 0
    $bText = ''
    try {
        $bText = (& $psql -h 127.0.0.1 -p 55432 -U loregraph -d $db -v ON_ERROR_STOP=1 -f $b1Sql 2>&1 | Out-String)
    } catch {
        $bExit = 1
        $bText = ($_ | Out-String)
    }
    if ($LASTEXITCODE -ne 0) { $bExit = $LASTEXITCODE }
    $bElapsedMs = [int]((Get-Date) - $bStart).TotalMilliseconds
    $a.WaitForExit(15000) | Out-Null
    if (-not $a.HasExited) { Stop-Process -Id $a.Id -Force; throw 'A did not finish' }
    # PowerShell 5.1 Start-Process can report a null ExitCode for a redirected psql
    # child even after it exits; rely on stderr and the DB post-state below instead.
    $errText = Get-Content $errA -Raw -ErrorAction SilentlyContinue
    if ($errText -and $errText.Trim()) { throw "A wrote stderr: $errText" }
    if ($bExit -eq 0) { throw 'B should have failed after A accepted' }
    if ($bText -notmatch 'not open') { throw "B failed for the wrong reason: $bText" }
    if ($bElapsedMs -lt 1000) { throw "B did not block on A's row lock (${bElapsedMs}ms)" }

    $state = (Invoke-Psql "SELECT status || '|' || revision FROM governance.change_request WHERE request_id='$requestId';").Trim()
    $reviews = (Invoke-Psql "SELECT count(*) FROM governance.change_review WHERE request_id='$requestId';").Trim()
    if ($state -ne 'accepted|2') { throw "unexpected request state: $state" }
    if ($reviews -ne '1') { throw "expected one review, got $reviews" }

    # Two concurrent applies: exactly one change_set may exist for the request.
    # As above, sleep AFTER apply_change_request() while the transaction still holds locks.
    Set-Content -LiteralPath $a2Sql -Encoding ASCII -Value "BEGIN; SELECT governance.apply_change_request('$requestId','{}'::jsonb,jsonb_build_object('status','accepted'),'qa-a'); SELECT pg_sleep(2); COMMIT;"
    Set-Content -LiteralPath $b2Sql -Encoding ASCII -Value "BEGIN; SELECT governance.apply_change_request('$requestId','{}'::jsonb,jsonb_build_object('status','accepted'),'qa-b'); COMMIT;"
    $a2 = Start-Process -FilePath $psql -PassThru -ArgumentList @('-h','127.0.0.1','-p','55432','-U','loregraph','-d',$db,'-v','ON_ERROR_STOP=1','-f',$a2Sql) -RedirectStandardOutput $outA -RedirectStandardError $errA
    $deadline2 = (Get-Date).AddSeconds(10)
    do {
        Start-Sleep -Milliseconds 100
        $active2 = (Invoke-Psql "SELECT count(*) FROM pg_stat_activity WHERE datname='$db' AND state='active' AND query LIKE '%pg_sleep(2)%' AND pid <> pg_backend_pid();").Trim()
    } until ($active2 -eq '1' -or (Get-Date) -gt $deadline2)
    if ($active2 -ne '1') { throw 'A2 did not reach post-apply sleep' }
    $b2Start = Get-Date
    $b2Exit = 0
    $b2Text = ''
    try {
        $b2Text = (& $psql -h 127.0.0.1 -p 55432 -U loregraph -d $db -v ON_ERROR_STOP=1 -f $b2Sql 2>&1 | Out-String)
    } catch {
        $b2Exit = 1
        $b2Text = ($_ | Out-String)
    }
    if ($LASTEXITCODE -ne 0) { $b2Exit = $LASTEXITCODE }
    $b2ElapsedMs = [int]((Get-Date) - $b2Start).TotalMilliseconds
    $a2.WaitForExit(15000) | Out-Null
    if (-not $a2.HasExited) { Stop-Process -Id $a2.Id -Force; throw 'A2 did not finish' }
    $errText2 = Get-Content $errA -Raw -ErrorAction SilentlyContinue
    if ($errText2 -and $errText2.Trim()) { throw "A2 wrote stderr: $errText2" }
    if ($b2Exit -eq 0) { throw 'B2 should have failed (one apply per request)' }
    if ($b2Text -notmatch 'already been applied') { throw "B2 failed for the wrong reason: $b2Text" }
    if ($b2ElapsedMs -lt 500) { throw "B2 did not block on A2's apply lock (${b2ElapsedMs}ms)" }
    $applies = (Invoke-Psql "SELECT count(*) FROM governance.change_set WHERE request_id='$requestId' AND rollback_of IS NULL;").Trim()
    if ($applies -ne '1') { throw "expected one apply, got $applies" }

    Write-Output "P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1 review_block_ms=$bElapsedMs apply_block_ms=$b2ElapsedMs"
    exit 0
} catch {
    Write-Output "P1_REVIEW_RACE_FAIL: $($_.Exception.Message)"
    exit 1
} finally {
    if ($requestId) {
        try {
            Invoke-Psql "BEGIN; DELETE FROM governance.change_set WHERE request_id IN (SELECT request_id FROM governance.change_request WHERE submitted_by='qa-seed'); DELETE FROM governance.change_review WHERE request_id IN (SELECT request_id FROM governance.change_request WHERE submitted_by='qa-seed'); DELETE FROM governance.change_request WHERE submitted_by='qa-seed'; COMMIT;" | Out-Null
        } catch { }
    }
    Remove-Item $a1Sql, $a2Sql, $b1Sql, $b2Sql, $outA, $errA, $bOut -Force -ErrorAction SilentlyContinue
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}
