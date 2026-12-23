$ErrorActionPreference = 'Stop'
# Local Desktop only, no service or credentials.
$exe = $env:PBI_EXE
$bin = Split-Path -Parent $exe
$dll = Get-ChildItem -Path $bin -Filter Microsoft.AnalysisServices.AdomdClient.dll -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $dll) { throw 'Desktop ADOMD client DLL not found' }
[void][Reflection.Assembly]::LoadFrom($dll.FullName)
$workspace = Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop\AnalysisServicesWorkspaces'
$ports = @(Get-ChildItem -Path $workspace -Filter msmdsrv.port.txt -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  $candidate = (Get-Content -LiteralPath $_.FullName -Raw).Replace([string][char]0,'').Trim()
  if ($candidate -match '^\d+
if ($port -notmatch '^\d+$') { throw 'Invalid local Desktop port' }
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
try {
  $conn.Open()
  $command = $conn.CreateCommand()
  $command.CommandText = Get-Content -LiteralPath 'docs\desktop-verification.dax' -Raw -Encoding UTF8
  $command.CommandTimeout = 30
  $reader = $command.ExecuteReader()
  $results = @()
  while ($reader.Read()) {
    if ($reader.IsDBNull(1)) { throw "Blank result for $($reader.GetValue(0))" }
    $actual = [decimal]$reader.GetValue(1)
    $expected = [decimal]$reader.GetValue(2)
    if ([math]::Abs($actual - $expected) -gt 0.01) { throw "Mismatch: $($reader.GetValue(0)): actual $actual expected $expected" }
    $results += [PSCustomObject]@{check=$reader.GetValue(0); actual=$actual; expected=$expected}
  }
  $reader.Close()
  if ($results.Count -ne 13) { throw "Expected 13 reconciliation rows, found $($results.Count)" }
  [PSCustomObject]@{status='PASS'; checks=$results} | ConvertTo-Json -Depth 5
} finally { $conn.Dispose() }
) {
    $listener = Get-NetTCPConnection -LocalPort ([int]$candidate) -State Listen -ErrorAction SilentlyContinue
    if ($listener) { $candidate }
  }
} | Select-Object -Unique)
if ($ports.Count -ne 1) { throw "Expected exactly one listening local Desktop model; found $($ports.Count)" }
$port = $ports[0]
if ($port -notmatch '^\d+$') { throw 'Invalid local Desktop port' }
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
try {
  $conn.Open()
  $command = $conn.CreateCommand()
  $command.CommandText = Get-Content -LiteralPath 'docs\desktop-verification.dax' -Raw -Encoding UTF8
  $command.CommandTimeout = 30
  $reader = $command.ExecuteReader()
  $results = @()
  while ($reader.Read()) {
    if ($reader.IsDBNull(1)) { throw "Blank result for $($reader.GetValue(0))" }
    $actual = [decimal]$reader.GetValue(1)
    $expected = [decimal]$reader.GetValue(2)
    if ([math]::Abs($actual - $expected) -gt 0.01) { throw "Mismatch: $($reader.GetValue(0)): actual $actual expected $expected" }
    $results += [PSCustomObject]@{check=$reader.GetValue(0); actual=$actual; expected=$expected}
  }
  $reader.Close()
  if ($results.Count -ne 13) { throw "Expected 13 reconciliation rows, found $($results.Count)" }
  [PSCustomObject]@{status='PASS'; checks=$results} | ConvertTo-Json -Depth 5
} finally { $conn.Dispose() }
