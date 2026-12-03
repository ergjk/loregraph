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

    # A reviews and holds the row lock for 3 seconds; B tries to reject.
    Set-Content -LiteralPath $a1Sql -Encoding ASCII -Value "BEGIN; SELECT governance.review_change_request('$requestId','accept','qa-a') FROM pg_sleep(3); COMMIT;"
    Set-Content -LiteralPath $b1Sql -Encoding ASCII -Value "BEGIN; SELECT governance.review_change_request('$requestId','reject','qa-b'); COMMIT;"
    $a = Start-Process -FilePath $psql -PassThru -ArgumentList @('-h','127.0.0.1','-p','55432','-U','loregraph','-d',$db,'-v','ON_ERROR_STOP=1','-f',$a1Sql) -RedirectStandardOutput $outA -RedirectStandardError $errA
    $deadline = (Get-Date).AddSeconds(10)
    do {
        Start-Sleep -Milliseconds 100
        $active = (Invoke-Psql "SELECT count(*) FROM pg_stat_activity WHERE datname='$db' AND state='active' AND query LIKE '%review_change_request%' AND pid <> pg_backend_pid();").Trim()
    } until ($active -eq '1' -or (Get-Date) -gt $deadline)
    if ($active -ne '1') { throw 'A did not reach review_change_request' }
    Start-Sleep -Milliseconds 300
    $bExit = 0
    $bText = ''
    try {
        $bText = (& $psql -h 127.0.0.1 -p 55432 -U loregraph -d $db -v ON_ERROR_STOP=1 -f $b1Sql 2>&1 | Out-String)
    } catch {
        $bExit = 1
        $bText = ($_ | Out-String)
    }
    if ($LASTEXITCODE -ne 0) { $bExit = $LASTEXITCODE }
    $a.WaitForExit(15000) | Out-Null
    if (-not $a.HasExited) { Stop-Process -Id $a.Id -Force; throw 'A did not finish' }
    if ($a.ExitCode -ne 0) { throw "A failed: $(Get-Content $errA -Raw)" }
    if ($bExit -eq 0) { throw 'B should have failed after A accepted' }
    if ($bText -notmatch 'not open') { throw "B failed for the wrong reason: $bText" }

    $state = (Invoke-Psql "SELECT status || '|' || revision FROM governance.change_request WHERE request_id='$requestId';").Trim()
    $reviews = (Invoke-Psql "SELECT count(*) FROM governance.change_review WHERE request_id='$requestId';").Trim()
    if ($state -ne 'accepted|2') { throw "unexpected request state: $state" }
    if ($reviews -ne '1') { throw "expected one review, got $reviews" }

    # Two concurrent applies: exactly one change_set may exist for the request.
    Set-Content -LiteralPath $a2Sql -Encoding ASCII -Value "BEGIN; SELECT governance.apply_change_request('$requestId','{}'::jsonb,jsonb_build_object('status','accepted'),'qa-a'); SELECT pg_sleep(2); COMMIT;"
    Set-Content -LiteralPath $b2Sql -Encoding ASCII -Value "BEGIN; SELECT governance.apply_change_request('$requestId','{}'::jsonb,jsonb_build_object('status','accepted'),'qa-b'); COMMIT;"
    $a2 = Start-Process -FilePath $psql -PassThru -ArgumentList @('-h','127.0.0.1','-p','55432','-U','loregraph','-d',$db,'-v','ON_ERROR_STOP=1','-f',$a2Sql) -RedirectStandardOutput $outA -RedirectStandardError $errA
    Start-Sleep -Milliseconds 300
    $b2Exit = 0
    $b2Text = ''
    try {
        $b2Text = (& $psql -h 127.0.0.1 -p 55432 -U loregraph -d $db -v ON_ERROR_STOP=1 -f $b2Sql 2>&1 | Out-String)
    } catch {
        $b2Exit = 1
        $b2Text = ($_ | Out-String)
    }
    if ($LASTEXITCODE -ne 0) { $b2Exit = $LASTEXITCODE }
    $a2.WaitForExit(15000) | Out-Null
    if (-not $a2.HasExited) { Stop-Process -Id $a2.Id -Force; throw 'A2 did not finish' }
    if ($a2.ExitCode -ne 0) { throw "A2 failed: $(Get-Content $errA -Raw)" }
    if ($b2Exit -eq 0) { throw 'B2 should have failed (one apply per request)' }
    if ($b2Text -notmatch 'already been applied') { throw "B2 failed for the wrong reason: $b2Text" }
    $applies = (Invoke-Psql "SELECT count(*) FROM governance.change_set WHERE request_id='$requestId' AND rollback_of IS NULL;").Trim()
    if ($applies -ne '1') { throw "expected one apply, got $applies" }

    Write-Output "P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1"
    exit 0
} catch {
    Write-Output "P1_REVIEW_RACE_FAIL: $($_.Exception.Message)"
    exit 1
} finally {
    if ($requestId) {
        try {
            Invoke-Psql "BEGIN; DELETE FROM governance.change_set WHERE request_id='$requestId'; DELETE FROM governance.change_review WHERE request_id='$requestId'; DELETE FROM governance.change_request WHERE request_id='$requestId'; COMMIT;" | Out-Null
        } catch { }
    }
    Remove-Item $a1Sql, $a2Sql, $b1Sql, $b2Sql, $outA, $errA, $bOut -Force -ErrorAction SilentlyContinue
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}
