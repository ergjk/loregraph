$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repo
$python = (Get-Command python).Source
$log = Join-Path $env:TEMP 'loregraph-api-auth.log'
$tokenFile = Join-Path $env:TEMP 'loregraph-api-auth.token'
Set-Content -Path $tokenFile -Value 'test-token' -Encoding ascii
$proc = $null
function Status([string]$Path, [string]$Token = '') {
    $params = @{ Uri = "http://127.0.0.1:8794$Path"; TimeoutSec = 10; UseBasicParsing = $true }
    if ($Token) { $params.Headers = @{ Authorization = "Bearer $Token" } }
    try { Invoke-WebRequest @params | Out-Null; return 200 } catch { return [int]$_.Exception.Response.StatusCode }
}
try {
    $proc = Start-Process -FilePath $python -ArgumentList 'src\loregraph\contract_api.py','--database','lg_p1_align','--port','8794','--token-file',$tokenFile `
        -PassThru -RedirectStandardError $log -RedirectStandardOutput ($log + '.out')
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 300
        try { if ((Status '/health') -eq 200) { break } } catch { }
    }
    if ((Status '/health') -ne 200) { throw "health should be public" }
    $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8794/health' -TimeoutSec 10
    if (-not $health.token_required) { throw 'health token_required should be true with --token-file' }
    if ((Status '/coverage') -ne 401) { throw "coverage without token must be 401" }
    if ((Status '/coverage' 'wrong') -ne 401) { throw "coverage with bad token must be 401" }
    if ((Status '/coverage' 'test-token') -ne 200) { throw "coverage with token must be 200" }
    $nonAscii = & curl.exe -s -o NUL -w "%{http_code}" -H "Authorization: Bearer 中文" http://127.0.0.1:8794/coverage
    if ($nonAscii -ne '401') { throw "non-ascii token must be 401, got $nonAscii" }
    'P2_API_AUTH_OK'
} finally {
    if ($proc -and -not $proc.HasExited) { Stop-Process -Id $proc.Id -Force }
    Remove-Item $tokenFile -Force -ErrorAction SilentlyContinue
}
