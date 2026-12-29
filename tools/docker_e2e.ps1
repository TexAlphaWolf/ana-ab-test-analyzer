# End to end for the abtest image, from PowerShell (also runs under pwsh on Linux in CI).
param([string]$Image = "abtest")
$ErrorActionPreference = "Continue"

$ver = (docker run --rm $Image --version | Out-String).Trim()
if ($ver -ne "abtest 1.0.0") { throw "bad version: $ver" }

$tmp = Join-Path ([System.IO.Path]::GetTempPath()) "abtest-e2e"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$f = Join-Path $tmp "exp.json"
@'
{"control":{"name":"control","visitors":10000,"conversions":1000},
 "variants":[{"name":"treatment","visitors":10000,"conversions":1150},
             {"name":"flat","visitors":10000,"conversions":1005}]}
'@ | Set-Content -Path $f

$out = docker run --rm -v "${f}:/data/exp.json:ro" $Image analyze /data/exp.json -f json | Out-String
if ($out -notmatch '"winner": "treatment"') { throw "unexpected output: $out" }

docker run --rm -v "${f}:/data/exp.json:ro" $Image analyze /data/exp.json --gate 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { throw "expected exit 0 with a winner, got $LASTEXITCODE" }
docker run --rm $Image analyze /data/missing.json 2>&1 | Out-Null
if ($LASTEXITCODE -ne 2) { throw "expected exit 2 on missing file, got $LASTEXITCODE" }

Remove-Item -Recurse -Force $tmp
Write-Host "docker e2e ok"
exit 0
