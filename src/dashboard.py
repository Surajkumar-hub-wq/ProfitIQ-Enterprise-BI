"""ProfitIQ analytics: independent fact-table aggregation, no UI dependencies."""
from dataclasses import dataclass
import pandas as pd
from src.validate import read, check

PAGES = (
    "Executive Overview", "Financial Analytics", "Sales Intelligence",
    "Budget vs Actual", "Inventory Intelligence", "Customer Analytics",
    "Forecasting & Scenarios", "Business Insights",
)


def load_data():
    """Validate packaged CSVs before enriching sales/inventory with dimensions."""
    tables = read()
    check(tables)
    branch = tables["dim_branch"]
    product = tables["dim_product"][["product_id", "product", "category"]]
    sales = tables["fact_sales"].merge(product, on="product_id", validate="many_to_one")
    sales = sales.merge(tables["dim_customer"], on="customer_id", validate="many_to_one")
    inventory = tables["fact_inventory"].merge(product, on="product_id", validate="many_to_one")
    finance = tables["fact_finance"].copy()
    facts = [sales, finance, inventory]
    for fact in facts:
        fact["month"] = fact["date"].str[:7]
        fact["year"] = fact["date"].str[:4]
    sales["gross_profit"] = sales["net_sales"] - sales["cogs"]
    sales["net_units"] = sales["quantity"] - sales["returned_units"]
    return tables["dim_date"], branch, sales, finance, inventory


def ratio(a, b):
    return float(a / b) if b else None


@dataclass
class Report:
    metrics: dict
    monthly: pd.DataFrame
    categories: pd.DataFrame
    products: pd.DataFrame
    customers: pd.DataFrame
    stock_categories: pd.DataFrame
    low_stock: pd.DataFrame
    branches: pd.DataFrame


def summarize(data, year="All", branch=0):
    calendar, branches, sales, finance, inventory = data
    if year not in ["All", *calendar["year"].astype(str).unique()]:
        raise ValueError("Invalid year")
    if branch not in [0, *branches["branch_id"]]:
        raise ValueError("Invalid branch")

    def scope(df):
        return df[(df["year"].eq(year) if year != "All" else pd.Series(True, index=df.index))
                  & (df["branch_id"].eq(branch) if branch else pd.Series(True, index=df.index))]

    s, f, i = map(scope, (sales, finance, inventory))
    # All calendar months, including months without sales, are represented.
    months = calendar.loc[(calendar["year"].astype(str) == year) if year != "All"
                          else calendar.index == calendar.index, "month"].unique()
    monthly = s.groupby("month")[["net_sales", "gross_profit"]].sum().reindex(months, fill_value=0)
    monthly = monthly.join(f.groupby("month")[["revenue_budget", "profit_budget", "opex"]].sum())
    monthly["operating_profit"] = monthly["gross_profit"] - monthly["opex"]
    monthly["variance"] = monthly["net_sales"] - monthly["revenue_budget"]
    monthly = monthly.rename_axis("month").reset_index()
    recent = monthly["net_sales"].tail(3)
    baseline = float(recent.mean()) if len(recent) == 3 else None

    latest = i[i["date"] == i["date"].max()]
    first = i[i["date"] == i["date"].min()]
    low = latest[latest["ending_units"] <= latest["reorder_point"]]
    repeat = int(s.groupby("customer_id").size().gt(1).sum())
    net, gross, cogs = map(float, [s.net_sales.sum(), s.gross_sales.sum(), s.cogs.sum()])
    gp, opex, budget = map(float, [s.gross_profit.sum(), f.opex.sum(), f.revenue_budget.sum()])
    discount, refund = map(float, [s.discount_amount.sum(), s.refund_amount.sum()])
    active = int(s.customer_id.nunique())
    stock = float(latest.ending_value.sum())
    metrics = dict(net=net, gross=gross, discount=discount, refund=refund, cogs=cogs,
                   gp=gp, opex=opex, op=gp-opex, margin=ratio(gp, net),
                   budget=budget, profit_budget=float(f.profit_budget.sum()),
                   variance=net-budget, attainment=ratio(net, budget), orders=len(s),
                   aov=ratio(net, len(s)), refund_rate=ratio(refund, gross-discount),
                   net_units=int(s.net_units.sum()), return_unit_rate=ratio(s.returned_units.sum(), s.quantity.sum()),
                   active=active, repeat=repeat, repeat_rate=ratio(repeat, active),
                   revenue_per_customer=ratio(net, active), stock=stock, low=len(low),
                   zero_stock=int(latest.ending_units.eq(0).sum()),
                   turnover=ratio(cogs, (stock+first.opening_value.sum())/2),
                   snapshot=str(latest.date.max()), baseline=baseline)
    categories = s.groupby("category", as_index=False)[["net_sales", "gross_profit"]].sum().sort_values("net_sales", ascending=False)
    products = s.groupby("product", as_index=False)[["net_sales", "gross_profit"]].sum().sort_values("gross_profit", ascending=False)
    customers = s.groupby("segment", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
    stock_categories = latest.groupby("category", as_index=False)["ending_value"].sum().sort_values("ending_value", ascending=False)
    location = branches[["branch_id", "branch"]]
    low_stock = low.merge(location, on="branch_id")[["branch", "product", "ending_units", "reorder_point", "ending_value"]]
    # Aggregate both independent facts by branch before joining.
    by_branch = s.groupby("branch_id")[["net_sales", "gross_profit"]].sum().join(
        f.groupby("branch_id")[["opex", "revenue_budget"]].sum(), how="outer").fillna(0)
    by_branch["operating_profit"] = by_branch["gross_profit"] - by_branch["opex"]
    by_branch = by_branch.reset_index().merge(location, on="branch_id")
    return Report(metrics, monthly, categories, products, customers, stock_categories, low_stock, by_branch)


def scenario(baseline, percent):
    """Sensitivity calculation only, not a trained prediction."""
    if baseline is None:
        return None, None
    return baseline * (1 + percent / 100), baseline * percent / 100
