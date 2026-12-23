@echo off
setlocal
set "PROFITIQ_ROOT=%~dp0"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $root=$env:PROFITIQ_ROOT; $data=(Resolve-Path -LiteralPath (Join-Path $root 'data')).Path; foreach($n in @('dim_date','dim_branch','dim_product','dim_customer','fact_sales','fact_finance','fact_inventory')) { if(-not (Test-Path -LiteralPath (Join-Path $data ($n+'.csv')) -PathType Leaf)) { throw ('Missing dataset: '+$n+'.csv') } }; $model=Join-Path $root 'native\ProfitIQ.SemanticModel\model.bim'; $doc=Get-Content -LiteralPath $model -Raw -Encoding UTF8 | ConvertFrom-Json; $param=@($doc.model.expressions | Where-Object {$_.name -eq 'DataFolder'}); if($param.Count -ne 1){throw 'DataFolder parameter not found or ambiguous'}; $path=$data.Replace([char]92,[char]47); $quoted=[char]34 + $path + [char]34; $param[0].expression=$quoted + ' meta [IsParameterQuery=true, Type='+[char]34+'Text'+[char]34+', IsParameterQueryRequired=true]'; $json=$doc | ConvertTo-Json -Depth 100; $check=$json | ConvertFrom-Json; if($check.model.tables.Count -ne 8){throw 'Model table count changed'}; [IO.File]::WriteAllText($model,$json,(New-Object Text.UTF8Encoding($false))); $project=Join-Path $root 'native\ProfitIQ.pbip'; Write-Host 'Configured local data folder:' $path; Write-Host 'Opening editable ProfitIQ project...'; Start-Process -FilePath $project"
if errorlevel 1 (
 echo Unable to configure or open ProfitIQ. Confirm you extracted the ZIP and installed Power BI Desktop.
 pause
 exit /b 1
)
echo.
echo In Power BI Desktop: Refresh data, run docs\desktop-verification.dax in DAX Query View, then Save As ProfitIQ.pbix.
pause
