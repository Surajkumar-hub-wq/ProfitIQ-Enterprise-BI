"""ProfitIQ — Python/Streamlit retail business intelligence dashboard."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.dashboard import PAGES, load_data, summarize, scenario

st.set_page_config(page_title="ProfitIQ | Enterprise BI", page_icon="📊", layout="wide")

@st.cache_data
def data():
    return load_data()

def money(n):
    if n is None:
        return "—"
    # INR crore/lakh notation; chart hover exposes the underlying values.
    sign = "-" if n < 0 else ""
    n = abs(n)
    return f"{sign}₹{n/1e7:,.2f} Cr" if n >= 1e7 else f"{sign}₹{n/1e5:,.2f} L" if n >= 1e5 else f"{sign}₹{n:,.2f}"

def percent(n):
    return "—" if n is None else f"{n:.1%}"

def number(n):
    return "—" if n is None else f"{n:,.0f}"

def cards(*items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)

def plot(fig, title):
    fig.update_layout(title=title, margin=dict(l=12, r=12, t=56, b=12),
                      hovermode="closest", legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

def bars(df, x, y, title):
    fig = px.bar(df, x=x, y=y, color_discrete_sequence=["#078783"],
                 labels={y: "INR", x: ""})
    plot(fig, title)

def lines(df, values, title):
    fig = px.line(df, x="month", y=values, markers=True,
                  color_discrete_sequence=["#078783", "#27476D", "#DBAD45"],
                  labels={"value": "INR", "month": "Month", "variable": "Metric"})
    plot(fig, title)

def table(df):
    st.dataframe(df, hide_index=True, use_container_width=True)

try:
    dataset = data()
except (FileNotFoundError, ValueError) as error:
    st.error(f"Data validation failed: {error}")
    st.stop()

st.sidebar.title("ProfitIQ")
st.sidebar.caption("Enterprise BI & Financial Analytics")
page = st.sidebar.radio("Dashboard page", PAGES)
year = st.sidebar.selectbox("Year", ["All", *sorted(dataset[0]["year"].astype(str).unique())])
options = {0: "All branches", **dict(zip(dataset[1].branch_id, dataset[1].branch))}
branch = st.sidebar.selectbox("Branch", list(options), format_func=options.get)
st.sidebar.caption("Synthetic retail data · Currency INR")
r = summarize(dataset, year, branch)
m = r.metrics
st.title(page)
st.caption(f"{year if year != 'All' else 'All years · 2024–2026'}  |  {options[branch]}")

if page == PAGES[0]:
    cards(("Net revenue", money(m["net"])), ("Gross profit", money(m["gp"])),
          ("Operating profit", money(m["op"])), ("Gross margin", percent(m["margin"])))
    left, right = st.columns(2)
    with left:
        lines(r.monthly, ["net_sales", "gross_profit"], "Monthly revenue & gross profit")
    with right:
        bars(r.categories, "category", "net_sales", "Revenue by category")
    st.subheader("Branch performance")
    table(r.branches[["branch", "net_sales", "gross_profit", "operating_profit"]].round(2))
elif page == PAGES[1]:
    cards(("Gross sales", money(m["gross"])), ("Discounts + refunds", money(m["discount"]+m["refund"])),
          ("COGS", money(m["cogs"])), ("Operating expenses", money(m["opex"])))
    left, right = st.columns(2)
    with left:
        st.subheader("Profit & loss")
        table(pd.DataFrame({"Line item": ["Gross sales", "Discounts", "Refunds", "Net revenue", "COGS", "Gross profit", "Operating expenses", "Operating profit"],
                            "INR": [m["gross"], -m["discount"], -m["refund"], m["net"], -m["cogs"], m["gp"], -m["opex"], m["op"]]}).round(2))
    with right:
        bars(r.categories, "category", "gross_profit", "Gross profit by category")
    lines(r.monthly, ["gross_profit", "operating_profit"], "Profit trend")
elif page == PAGES[2]:
    cards(("Orders", number(m["orders"])), ("Average order value", money(m["aov"])),
          ("Net revenue", money(m["net"])), ("Refund rate (value)", percent(m["refund_rate"])))
    left, right = st.columns(2)
    with left:
        bars(r.categories, "category", "net_sales", "Revenue by category")
    with right:
        st.subheader("Top 10 products by gross profit")
        table(r.products.head(10).round(2))
    st.caption(f"Net units: {number(m['net_units'])} · Return unit rate: {percent(m['return_unit_rate'])}")
elif page == PAGES[3]:
    cards(("Revenue budget", money(m["budget"])), ("Actual revenue", money(m["net"])),
          ("Variance", money(m["variance"])), ("Attainment", percent(m["attainment"])))
    plot(px.bar(r.monthly, x="month", y=["net_sales", "revenue_budget"], barmode="group",
                color_discrete_sequence=["#078783", "#27476D"], labels={"value": "INR", "variable": "Metric"}), "Monthly budget vs actual")
    bars(r.monthly, "month", "variance", "Monthly revenue variance")
    table(r.monthly[["month", "revenue_budget", "net_sales", "variance"]].round(2))
elif page == PAGES[4]:
    cards(("Ending stock value", money(m["stock"])), ("Low-stock positions", number(m["low"])),
          ("Inventory turnover", "—" if m["turnover"] is None else f"{m['turnover']:.2f}×"),
          ("Snapshot date", m["snapshot"]))
    bars(r.stock_categories, "category", "ending_value", "Ending stock value by category")
    st.subheader("Stock positions at or below reorder point")
    table(r.low_stock.round(2))
    st.caption(f"Zero-stock positions: {number(m['zero_stock'])}. Stock uses latest month only; turnover is period COGS / mean opening and ending inventory, not annualized.")
elif page == PAGES[5]:
    cards(("Active customers", number(m["active"])), ("Repeat customers", number(m["repeat"])),
          ("Repeat purchase rate", percent(m["repeat_rate"])), ("Revenue / customer", money(m["revenue_per_customer"])))
    left, right = st.columns(2)
    with left:
        bars(r.customers, "segment", "net_sales", "Net revenue by customer segment")
    with right:
        lines(r.monthly, ["net_sales"], "Monthly customer revenue")
    st.caption("Repeat customers placed more than one order within the selected scope.")
elif page == PAGES[6]:
    change = st.slider("Scenario adjustment (%)", -20, 20, 0, 5)
    projected, delta = scenario(m["baseline"], change)
    cards(("3-month baseline", money(m["baseline"])), ("Scenario revenue", money(projected)),
          ("Change vs baseline", money(delta)), ("Adjustment", f"{change:+d}%"))
    lines(r.monthly.tail(6), ["net_sales"], "Recent monthly revenue")
    if projected is not None:
        bars(pd.DataFrame({"Case": ["Baseline", "Scenario"], "Revenue": [m["baseline"], projected]}),
             "Case", "Revenue", "Revenue sensitivity")
    st.info("Scenario uses a trailing three-month mean and an editable assumption; it is not a trained forecast.")
else:
    cards(("Budget gap", money(m["variance"])), ("Gross margin", percent(m["margin"])),
          ("Operating profit", money(m["op"])), ("Low-stock positions", number(m["low"])))
    st.subheader("Findings")
    st.write(f"Revenue {'exceeds' if m['variance'] >= 0 else 'falls short of'} budget by {money(abs(m['variance']))}.")
    if not r.categories.empty and not r.products.empty:
        st.write(f"Highest revenue category: {r.categories.iloc[0]['category']}. Highest gross-profit product: {r.products.iloc[0]['product']}.")
    st.write(f"{number(m['low'])} stock positions are at or below reorder point.")
    left, right = st.columns(2)
    with left:
        bars(r.products.head(10), "product", "gross_profit", "Top products by gross profit")
    with right:
        bars(r.monthly, "month", "variance", "Monthly budget gap")
    st.subheader("Recommended analysis")
    st.write("Investigate budget deviations, product margins and discount mix; prioritize low-stock positions using demand history. Validate on real data before implementing decisions.")

st.sidebar.download_button("Download monthly metrics (CSV)", r.monthly.to_csv(index=False).encode("utf-8"),
                           file_name="profitiq_monthly.csv", mime="text/csv")
st.caption("Portfolio demonstration · All records fictional · Power BI report is a separate deliverable.")
