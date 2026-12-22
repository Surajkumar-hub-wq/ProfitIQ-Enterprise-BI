"""Generate deterministic fictional retail data (INR, 2024–2026)."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
def generate(out=ROOT/'data', seed=2027, n=120_000):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(seed)
    dates=pd.date_range('2024-01-01','2026-12-31')
    d=pd.DataFrame({'date':dates,'year':dates.year,'quarter':dates.quarter,'month_number':dates.month,'month':dates.strftime('%Y-%m'),'month_start':dates.to_period('M').to_timestamp()})
    branches=pd.DataFrame([(i+1,c,r) for i,(c,r) in enumerate([('Delhi','North'),('Jaipur','North'),('Mumbai','West'),('Pune','West'),('Bengaluru','South'),('Chennai','South'),('Kolkata','East'),('Patna','East')])],columns=['branch_id','branch','region'])
    products=pd.DataFrame({'product_id':np.arange(1,121),'product':[f'{cat} {i%30+1:02d}' for i,cat in enumerate(np.repeat(['Electronics','Home','Fashion','Grocery'],30))],'category':np.repeat(['Electronics','Home','Fashion','Grocery'],30)})
    products['list_price']=np.round(rng.uniform(150,5000,120),2)
    products['unit_cost']=np.round(products.list_price*rng.uniform(.45,.87,120),2)
    customers=pd.DataFrame({'customer_id':np.arange(1,8001),'segment':rng.choice(['Consumer','Small Business','Corporate'],8000,p=[.68,.22,.10])})
    # Seasonality and growth are simulated, not signals from real customers.
    w=np.asarray(1+.25*(dates.month>=10)+.13*(dates.year-2024),dtype=float);w=w/w.sum()
    dt=rng.choice(dates,n,p=w)
    pid=rng.integers(1,121,n);bid=rng.integers(1,9,n);cid=rng.integers(1,8001,n)
    qty=rng.integers(1,5,n);returned=rng.binomial(qty,.045)
    discount=rng.choice([0,.05,.10,.15,.25],n,p=[.32,.20,.24,.17,.07])
    price=products.list_price.to_numpy()[pid-1];cost=products.unit_cost.to_numpy()[pid-1]
    gross=np.round(qty*price,2);disc=np.round(gross*discount,2)
    refund=np.round((gross-disc)*returned/qty,2)
    net=np.round(gross-disc-refund,2);cogs=np.round((qty-returned)*cost,2)
    sales=pd.DataFrame(dict(sale_id=np.arange(1,n+1),date=dt,branch_id=bid,product_id=pid,customer_id=cid,quantity=qty,returned_units=returned,gross_sales=gross,discount_amount=disc,refund_amount=refund,net_sales=net,cogs=cogs))
    # 1 transaction/order line = 1 order for this dataset.
    months=pd.date_range(dates.min(),dates.max(),freq='MS')
    finance=pd.MultiIndex.from_product([months,branches.branch_id],names=['date','branch_id']).to_frame(index=False)
    hist=sales.assign(date=sales.date.dt.to_period('M').dt.to_timestamp()).groupby(['date','branch_id']).net_sales.sum()
    # Independent planned monthly budgets, not calculated from actual sales.
    base=1200000*(1+.13*(finance.date.dt.year-2024))*(1+.25*(finance.date.dt.month>=10))
    finance['revenue_budget']=np.round(base*rng.uniform(.8,1.2,len(finance)),2)
    finance['profit_budget']=np.round(finance.revenue_budget*.16,2)
    finance['opex']=np.round(rng.uniform(170000,310000,len(finance)),2)
    # Stock simulation, independent of realized sales. Beginning/receipts/net demand/ending reconcile.
    inv=pd.MultiIndex.from_product([months,branches.branch_id,products.product_id],names=['date','branch_id','product_id']).to_frame(index=False)
    inv['opening_units']=0;inv['receipts_units']=0;inv['net_units_sold']=0;inv['ending_units']=0
    demand=sales.assign(date=sales.date.dt.to_period('M').dt.to_timestamp(),net_units=sales.quantity-sales.returned_units).groupby(['date','branch_id','product_id']).net_units.sum()
    inv['net_units_sold']=inv.set_index(['date','branch_id','product_id']).index.map(demand).fillna(0).astype(int)
    last={}; openings=[]; receipts=[]; endings=[]
    for i,r in enumerate(inv.itertuples(index=False)):
        key=(r.branch_id,r.product_id);op=last.get(key,int(rng.integers(15,100)))
        receipt=max(0,int(r.net_units_sold)-op)+int(rng.integers(0,25))
        # Limit excessive accumulation by reducing replenishment (never negative).
        if op>60: receipt=max(0,int(r.net_units_sold)-op)
        end=op+receipt-int(r.net_units_sold);last[key]=end
        openings.append(op); receipts.append(receipt); endings.append(end)
    inv['opening_units']=openings;inv['receipts_units']=receipts;inv['ending_units']=endings
    inv['unit_cost']=inv.product_id.map(products.set_index('product_id').unit_cost)
    inv['opening_value']=np.round(inv.opening_units*inv.unit_cost,2)
    inv['ending_value']=np.round(inv.ending_units*inv.unit_cost,2)
    inv['reorder_point']=10
    tables={'dim_date':d,'dim_branch':branches,'dim_product':products,'dim_customer':customers,'fact_sales':sales,'fact_finance':finance,'fact_inventory':inv}
    for name,df in tables.items(): df.to_csv(out/f'{name}.csv',index=False,date_format='%Y-%m-%d')
    return tables
if __name__=='__main__':
    for k,v in generate().items(): print(k,len(v))
