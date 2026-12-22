"""Generate self-contained offline interactive HTML report from validated CSVs."""
import json
from src.validate import read,check,ROOT
import pandas as pd
t=read();check(t)
s=t['fact_sales'].merge(t['dim_product'][['product_id','category','product']],on='product_id').merge(t['dim_customer'],on='customer_id')
f=t['fact_finance'];i=t['fact_inventory'].merge(t['dim_product'][['product_id','category']],on='product_id');b=t['dim_branch']
s['month']=s.date.str[:7];f['month']=f.date.str[:7];s['gp']=s.net_sales-s.cogs
def rows(df,key,value):
    return [[str(k),round(float(v),2)] for k,v in df.groupby(key)[value].sum().sort_values(ascending=False).items()]
def monthly(df,key):
    return {str(k):round(float(v),2) for k,v in df.groupby('month')[key].sum().items()}
data={}
for year in ['All','2024','2025','2026']:
 for bid in [0,*b.branch_id]:
    def filt(df):return df.loc[(df.date.str.startswith(year) if year!='All' else True)&((df.branch_id==bid) if bid else True)] if (year!='All' or bid) else df
    a=filt(s);g=filt(f);h=filt(i);latest=h[h.date==h.date.max()];start=h[h.date==h.date.min()]
    net=a.net_sales.sum();gp=a.gp.sum();exp=g.opex.sum();bud=g.revenue_budget.sum()
    count=a.customer_id.nunique();repeat=(a.groupby('customer_id').size()>1).sum()
    month=monthly(a,'net_sales');budmonth=monthly(g,'revenue_budget');gpmonth=monthly(a,'gp')
    byproduct=a.groupby('product').agg(revenue=('net_sales','sum'),gp=('gp','sum')).sort_values('gp',ascending=False)
    data[f'{year}|{bid}']={'net':float(net),'gp':float(gp),'opex':float(exp),'budget':float(bud),'profitbudget':float(g.profit_budget.sum()),'gross':float(a.gross_sales.sum()),'discount':float(a.discount_amount.sum()),'refund':float(a.refund_amount.sum()),'cogs':float(a.cogs.sum()),'orders':len(a),'customers':int(count),'repeat':int(repeat),'stock':float(latest.ending_value.sum()),'low':int((latest.ending_units<=latest.reorder_point).sum()),'turnover':float(a.cogs.sum()/((latest.ending_value.sum()+start.opening_value.sum())/2)),'month':month,'budgetmonth':budmonth,'gpmonth':gpmonth,'category':rows(a,'category','net_sales'),'grosscategory':rows(a,'category','gp'),'customersegment':rows(a,'segment','net_sales'),'stockcat':rows(latest,'category','ending_value'),'products':[[str(k),round(float(r.revenue),2),round(float(r.gp),2)] for k,r in byproduct.head(10).iterrows()],'baseline':sum(list(month.values())[-3:])/3,'latest':str(h.date.max())}
html=(ROOT/'preview/template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__BRANCHES__',json.dumps([[0,'All branches']]+b[['branch_id','branch']].values.tolist()))
(ROOT/'preview/ProfitIQ.html').write_text(html)
print('Preview scenarios:',len(data))
