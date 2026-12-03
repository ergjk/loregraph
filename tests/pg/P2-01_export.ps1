# P2-01_export.ps1 - read-only contract JSONL export against the isolated P1 database.
[CmdletBinding()]
param(
  [string]$Database = 'lg_p1_align',
  [string]$DataDir = 'D:\loregraph-pg-acceptance\data',
  [int]$Port = 55432,
  [string]$Psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe'
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$pwFile = Join-Path (Split-Path -Parent $DataDir) 'pw.txt'
$env:PGPASSWORD = (Get-Content $pwFile -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'
$env:PYTHONPATH = Join-Path $repo 'src'
$out = Join-Path $env:TEMP ("loregraph-p2-export-{0}.jsonl" -f ([guid]::NewGuid().ToString('N')))
$seed = Join-Path $env:TEMP ("loregraph-p2-run-{0}.sql" -f ([guid]::NewGuid().ToString('N')))
$py = if (Get-Command python -ErrorAction SilentlyContinue) { 'python' } else { 'py' }

$seedSql = @'
INSERT INTO runtime.processing_run(run_id,kind,status,model,prompt_hash,schema_version,params,token_usage,failures,version_id,finished_at)
SELECT '11111111-1111-4111-8111-111111111111'::uuid,'extraction','DONE','test-model','sha256:'||repeat('b',64),'1.0.0','{"temperature":0}'::jsonb,'{"input":1,"output":1}'::jsonb,'[]'::jsonb,v.version_id,now()
FROM source.source_version v JOIN source.document d ON d.document_id=v.document_id
WHERE d.work_id='p1_mini' AND v.version_no=2
ON CONFLICT (run_id) DO NOTHING;
'@
[System.IO.File]::WriteAllText($seed, $seedSql, (New-Object System.Text.UTF8Encoding($false)))

try {
  & $Psql -h 127.0.0.1 -p $Port -U loregraph -d $Database -v ON_ERROR_STOP=1 -q -f $seed
  if ($LASTEXITCODE -ne 0) { throw "run fixture failed ($LASTEXITCODE)" }

  & $py (Join-Path $repo 'src\loregraph\contract_export.py') export --database $Database --out $out --quiet
  if ($LASTEXITCODE -ne 0) { throw "export failed ($LASTEXITCODE)" }

  & $py -m loregraph.contract validate $out --jsonl
  if ($LASTEXITCODE -ne 0) { throw "contract validation failed ($LASTEXITCODE)" }

  & $py -c @"
import json, sys
from collections import Counter
lines = [json.loads(line) for line in open(sys.argv[1], encoding='utf-8') if line.strip()]
counts = Counter(item['object_type'] for item in lines)
expected = {'Work': 1, 'Document': 1, 'SourceVersion': 2, 'Chapter': 4, 'Span': 8, 'Evidence': 8, 'Alignment': 1, 'ExtractionRun': 1}
assert len(lines) == 26, len(lines)
assert dict(counts) == expected, dict(counts)
assert all(item['contract_version'] == '1.0.0' for item in lines)
print('P2_EXPORT_OK objects=26 by_type=' + json.dumps(dict(sorted(counts.items())), sort_keys=True))
"@ $out
  if ($LASTEXITCODE -ne 0) { throw "shape assertion failed ($LASTEXITCODE)" }
}
finally {
  & $Psql -h 127.0.0.1 -p $Port -U loregraph -d $Database -v ON_ERROR_STOP=1 -q -c "DELETE FROM runtime.processing_run WHERE run_id='11111111-1111-4111-8111-111111111111'::uuid;"
  Remove-Item $out -Force -ErrorAction SilentlyContinue
  Remove-Item $seed -Force -ErrorAction SilentlyContinue
  $env:PGPASSWORD = $null
  $env:PYTHONPATH = $null
}
