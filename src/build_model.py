from pathlib import Path
import json
from src.validate import read,ROOT
t=read()
out=ROOT/'powerbi'
measures=[]
def m(name,expr,folder,fmt='#,##0.00'):
    measures.append((name,expr,folder,fmt))
money='₹#,##0.00'
pct='0.0%'
for name,col in [('Gross Sales','gross_sales'),('Discounts','discount_amount'),('Refunds','refund_amount'),('Net Revenue','net_sales'),('Cost of Goods Sold','cogs')]:m(name,f'SUM(fact_sales[{col}])','Finance',money)
for a,e in [('Gross Profit','[Net Revenue] - [Cost of Goods Sold]'),('Revenue Budget','IF(NOT [Invalid Finance Grain], SUM(fact_finance[revenue_budget]))'),('Operating Expenses','IF(NOT [Invalid Finance Grain], SUM(fact_finance[opex]))'),('Operating Profit','IF(NOT [Invalid Finance Grain], [Gross Profit] - [Operating Expenses])'),('Profit Budget','IF(NOT [Invalid Finance Grain], SUM(fact_finance[profit_budget]))'),('Revenue Variance','IF(NOT ISBLANK([Revenue Budget]), [Net Revenue] - [Revenue Budget])'),('Profit Variance','IF(NOT ISBLANK([Profit Budget]), [Operating Profit] - [Profit Budget])'),('Average Order Value','DIVIDE([Net Revenue], [Orders])')]:m(a,e,'Finance',money)
m('Invalid Finance Grain','ISCROSSFILTERED(dim_product) || ISCROSSFILTERED(dim_customer) || ISFILTERED(dim_date[date])','Diagnostics','General')
for a,e in [('Gross Margin %','DIVIDE([Gross Profit], [Net Revenue])'),('Operating Margin %','DIVIDE([Operating Profit], [Net Revenue])'),('Discount Rate %','DIVIDE([Discounts], [Gross Sales])'),('Refund Rate %','DIVIDE([Refunds], [Gross Sales] - [Discounts])'),('Revenue Variance %','DIVIDE([Revenue Variance], [Revenue Budget])'),('Budget Attainment %','DIVIDE([Net Revenue], [Revenue Budget])'),('Profit Variance %','DIVIDE([Profit Variance], [Profit Budget])')]:m(a,e,'Finance',pct)
for a,e in [('Orders','COUNTROWS(fact_sales)'),('Units Sold','SUM(fact_sales[quantity])'),('Returned Units','SUM(fact_sales[returned_units])'),('Net Units','[Units Sold] - [Returned Units]'),('Active Customers','DISTINCTCOUNT(fact_sales[customer_id])'),('Repeat Customers','COUNTROWS(FILTER(VALUES(fact_sales[customer_id]), CALCULATE([Orders]) > 1))'),('Active Branches','DISTINCTCOUNT(fact_sales[branch_id])'),('Active Products','DISTINCTCOUNT(fact_sales[product_id])')]:m(a,e,'Sales','#,##0')
for a,e in [('Repeat Customer %','DIVIDE([Repeat Customers], [Active Customers])'),('Return Unit Rate %','DIVIDE([Returned Units], [Units Sold])')]:m(a,e,'Sales',pct)
for a,e in [('Revenue per Customer','DIVIDE([Net Revenue], [Active Customers])'),('Gross Profit per Customer','DIVIDE([Gross Profit], [Active Customers])')]:m(a,e,'Customer',money)
m('Orders per Customer','DIVIDE([Orders], [Active Customers])','Customer')
for a,base,period in [('Revenue PY','Net Revenue','YEAR'),('Revenue PM','Net Revenue','MONTH'),('Gross Profit PY','Gross Profit','YEAR'),('Orders PY','Orders','YEAR')]:m(a,f'CALCULATE([{base}], DATEADD(dim_date[date], -1, {period}))','Time',money if base!='Orders' else '#,##0')
for a,b,prior in [('Revenue YoY %','Net Revenue','Revenue PY'),('Revenue MoM %','Net Revenue','Revenue PM'),('Gross Profit YoY %','Gross Profit','Gross Profit PY'),('Orders YoY %','Orders','Orders PY')]:m(a,f'DIVIDE([{b}] - [{prior}], [{prior}])','Time',pct)
m('Revenue YTD','TOTALYTD([Net Revenue], dim_date[date])','Time',money)
m('Gross Profit YTD','TOTALYTD([Gross Profit], dim_date[date])','Time',money)
m('Latest Stock Date','MAX(fact_inventory[date])','Inventory','yyyy-mm-dd')
for a,col in [('Ending Stock Units','ending_units'),('Ending Stock Value','ending_value'),('Opening Stock Value','opening_value')]:
    date='MIN' if a.startswith('Opening') else 'MAX'
    m(a,f'IF(NOT ISCROSSFILTERED(dim_customer) && NOT ISFILTERED(dim_date[date]), VAR SnapshotDate = {date}(fact_inventory[date]) RETURN CALCULATE(SUM(fact_inventory[{col}]), KEEPFILTERS(fact_inventory[date] = SnapshotDate)))','Inventory',money if 'Value' in a else '#,##0')
m('Low Stock Positions','IF(NOT ISCROSSFILTERED(dim_customer) && NOT ISFILTERED(dim_date[date]), VAR SnapshotDate = [Latest Stock Date] RETURN CALCULATE(COUNTROWS(FILTER(fact_inventory, fact_inventory[ending_units] <= fact_inventory[reorder_point])), KEEPFILTERS(fact_inventory[date] = SnapshotDate)))','Inventory','#,##0')
m('Zero Stock Positions','IF(NOT ISCROSSFILTERED(dim_customer) && NOT ISFILTERED(dim_date[date]), VAR SnapshotDate = [Latest Stock Date] RETURN CALCULATE(COUNTROWS(FILTER(fact_inventory, fact_inventory[ending_units] = 0)), KEEPFILTERS(fact_inventory[date] = SnapshotDate)))','Inventory','#,##0')
m('Average Inventory Value','IF(NOT ISBLANK([Ending Stock Value]), DIVIDE([Opening Stock Value] + [Ending Stock Value], 2))','Inventory',money)
m('Inventory Turnover','DIVIDE([Cost of Goods Sold], [Average Inventory Value])','Inventory','0.00')
m('Inventory Days','DIVIDE(COUNTROWS(VALUES(dim_date[date])), [Inventory Turnover])','Inventory','0.0')
m('Trailing 3M Revenue Baseline','VAR LastMonth = MAX(dim_date[month_start]) VAR RangeStart = EDATE(LastMonth, -2) VAR Period = FILTER(ALL(dim_date), dim_date[date] >= RangeStart && dim_date[date] <= EOMONTH(LastMonth, 0)) RETURN IF(COUNTROWS(SUMMARIZE(Period, dim_date[month_start])) = 3, DIVIDE(CALCULATE([Net Revenue], Period), 3))','Scenario',money)
m('Scenario Revenue','[Trailing 3M Revenue Baseline] * (1 + SELECTEDVALUE(scenario[change], 0))','Scenario',money)
m('Scenario Revenue Delta','[Scenario Revenue] - [Trailing 3M Revenue Baseline]','Scenario',money)
# Shared explicit CSV types and native model TMDL script.
types={}
for name,df in t.items():
    types[name]={c:('date' if c in ('date','month_start') else 'int64' if df[c].dtype.kind in 'iu' else 'decimal' if df[c].dtype.kind=='f' else 'string') for c in df.columns}
mtype={'date':'type date','int64':'Int64.Type','decimal':'Currency.Type','string':'type text'}
def query(name):
    cols=types[name]
    return f'let\n    Source = Csv.Document(File.Contents(DataFolder & "/{name}.csv"), [Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n    Typed = Table.TransformColumnTypes(Headers, {{{", ".join("{"+json.dumps(c)+", "+mtype[v]+"}" for c,v in cols.items())}}}, "en-US")\nin\n    Typed'
for name in t: (out/f'{name}.pq').write_text(query(name)+'\n')
script=['createOrReplace','','\texpression DataFolder = "C:/ProfitIQ/data"','']
for name,cols in types.items():
    script+=['\ttable '+name,'']
    if name=='fact_sales':
        for a,e,folder,fmt in measures:
            script += [f"\t\tmeasure '{a}' = {e}",f'\t\t\tformatString: {fmt}',f'\t\t\tdisplayFolder: {folder}','']
    for col,typ in cols.items():
        script += [f'\t\tcolumn {col}',f'\t\t\tdataType: {typ if typ!="date" else "dateTime"}','\t\t\tsummarizeBy: none',f'\t\t\tsourceColumn: {col}']
        if typ=='date':script+=['\t\t\tformatString: yyyy-mm-dd']
        script+=['']
    script += [f'\t\tpartition {name} = m','\t\t\tmode: import','\t\t\tsource =']+['\t\t\t\t'+line for line in query(name).splitlines()]+['']
script+=['\ttable scenario','\t\tcolumn change','\t\t\tdataType: decimal','\t\t\tformatString: 0%','\t\t\tsummarizeBy: none','\t\t\tsourceColumn: change','\t\tpartition scenario = m','\t\t\tmode: import','\t\t\tsource = #table(type table [change=number], {{-0.2},{-0.1},{0},{0.1},{0.2}})','']
for fact,dims in [('fact_sales',['dim_date','dim_branch','dim_product','dim_customer']),('fact_finance',['dim_date','dim_branch']),('fact_inventory',['dim_date','dim_branch','dim_product'])]:
    for dim in dims:
        key={'dim_date':'date','dim_branch':'branch_id','dim_product':'product_id','dim_customer':'customer_id'}[dim]
        script += [f'\trelationship {fact}_{dim}',f'\t\tfromColumn: {fact}.{key}',f'\t\ttoColumn: {dim}.{key}','']
(out/'ProfitIQ-model.tmdl').write_text('\n'.join(script)+'\n')
(out/'measures.dax').write_text('\n\n'.join(f'// {folder}\n{a} = {e}' for a,e,folder,fmt in measures)+'\n')
(out/'measure_catalog.json').write_text(json.dumps([dict(name=a,expression=e,folder=f,format=fmt) for a,e,f,fmt in measures],indent=2))
(out/'ProfitIQ-theme.json').write_text(json.dumps({'name':'ProfitIQ | Teal & Ink','dataColors':['#087F8C','#2B59C3','#F59E0B','#DA4167','#6B7280','#21A179'],'background':'#F5F7FA','foreground':'#182B49','tableAccent':'#087F8C'},indent=2))
print(len(measures),'DAX measures generated')
