"""Fail-fast integrity checks and reconciliation; usable in CI."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
NAMES=['dim_date','dim_branch','dim_product','dim_customer','fact_sales','fact_finance','fact_inventory']
def read(folder=ROOT/'data'):
    return {n:pd.read_csv(Path(folder)/f'{n}.csv') for n in NAMES}
def check(t):
    d,b,p,c,s,f,i=(t[n] for n in NAMES)
    def req(v,msg):
        if not bool(v): raise ValueError(msg)
    def close(a,b,msg):req(np.allclose(a,b,atol=.011,rtol=0),msg)
    for n,x in t.items():req(not x.isna().any().any(),f'{n}: nulls')
    for n,x,cols in [('date',d,['date']),('branch',b,['branch_id']),('product',p,['product_id']),('customer',c,['customer_id']),('sale',s,['sale_id']),('finance',f,['date','branch_id']),('inventory',i,['date','branch_id','product_id'])]:req(not x.duplicated(cols).any(),f'{n}: duplicate keys')
    for x,keys in [(s,['date','branch_id','product_id','customer_id']),(f,['date','branch_id']),(i,['date','branch_id','product_id'])]:
        for key in keys:
            ref={'date':d,'branch_id':b,'product_id':p,'customer_id':c}[key]
            req(x[key].isin(ref[key]).all(),f'orphan {key}')
    req((s.quantity>0).all() and (s.returned_units.between(0,s.quantity)).all(),'invalid quantity/returns')
    req((s[['gross_sales','discount_amount','refund_amount','net_sales','cogs']]>=0).all().all(),'negative monetary values')
    close(s.net_sales,s.gross_sales-s.discount_amount-s.refund_amount,'net sales reconciliation')
    close(s.cogs,(s.quantity-s.returned_units)*s.product_id.map(p.set_index('product_id').unit_cost),'COGS reconciliation')
    req((f[['revenue_budget','profit_budget','opex']]>=0).all().all(),'negative finance values')
    req((i[['opening_units','receipts_units','net_units_sold','ending_units']]>=0).all().all(),'negative stock')
    req((i.opening_units+i.receipts_units-i.net_units_sold==i.ending_units).all(),'stock roll-forward')
    for field in ('opening','ending'):close(i[f'{field}_value'],i[f'{field}_units']*i.unit_cost,f'{field} stock valuation')
    j=i.sort_values(['branch_id','product_id','date']);lag=j.groupby(['branch_id','product_id']).ending_units.shift().dropna();req((j.loc[lag.index,'opening_units']==lag).all(),'stock continuity')
    sold=s.assign(date=s.date.str[:7]+'-01',net_units=s.quantity-s.returned_units).groupby(['date','branch_id','product_id']).net_units.sum()
    actual=i.set_index(['date','branch_id','product_id']).net_units_sold
    req((actual==sold.reindex(actual.index,fill_value=0)).all(),'inventory sales mismatch')
    req(len(f)==d.month.nunique()*len(b) and len(i)==d.month.nunique()*len(b)*len(p),'monthly coverage')
    return {'rows':{n:len(x) for n,x in t.items()},'net_sales':round(s.net_sales.sum(),2),'gross_profit':round((s.net_sales-s.cogs).sum(),2),'opex':round(f.opex.sum(),2),'operating_profit':round(s.net_sales.sum()-s.cogs.sum()-f.opex.sum(),2),'revenue_budget':round(f.revenue_budget.sum(),2),'distinct_customers':int(s.customer_id.nunique()),'status':'PASS'}
if __name__=='__main__': print(json.dumps(check(read()),indent=2))
