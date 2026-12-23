$ErrorActionPreference = 'Stop'
$workspace = Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop\AnalysisServicesWorkspaces'
$ports = @(Get-ChildItem -Path $workspace -Filter msmdsrv.port.txt -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  $candidate = (Get-Content -LiteralPath $_.FullName -Raw).Replace([string][char]0,'').Trim()
  if ($candidate -match '^\d+$') {
    $listener = Get-NetTCPConnection -LocalPort ([int]$candidate) -State Listen -ErrorAction SilentlyContinue
    if ($listener) { $candidate }
  }
} | Select-Object -Unique)
if ($ports.Count -ne 1) { throw "Expected exactly one listening local Desktop model; found $($ports.Count)" }
$port = $ports[0]
if (-not (Test-Path -LiteralPath $env:PBI_ADOMD_VERIFIER)) { throw 'Built ADOMD verifier missing' }
& dotnet $env:PBI_ADOMD_VERIFIER $port (Resolve-Path 'docs/desktop-verification.dax').Path
if ($LASTEXITCODE -ne 0) { throw "ADOMD verifier failed: $LASTEXITCODE" }
