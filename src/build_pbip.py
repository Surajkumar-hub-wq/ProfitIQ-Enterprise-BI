"""Generate editable Power BI Project files; requires Desktop for runtime validation."""
from pathlib import Path
import argparse
import json
import re
from src.validate import read, ROOT

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
PAGES = [
    ("Executive Overview", ["Net Revenue", "Gross Profit", "Operating Profit", "Gross Margin %"], ("dim_date","month",["Net Revenue","Gross Profit"]), ("dim_branch","branch",["Net Revenue","Operating Profit"])),
    ("Financial Analytics", ["Gross Sales", "Discounts", "Refunds", "Operating Expenses"], ("dim_date","month",["Gross Profit","Operating Profit"]), ("dim_product","category",["Gross Profit"])),
    ("Sales Intelligence", ["Orders", "Average Order Value", "Net Units", "Return Unit Rate %"], ("dim_date","month",["Orders"]), ("dim_product","category",["Net Revenue","Gross Profit"])),
    ("Budget vs Actual", ["Revenue Budget", "Net Revenue", "Revenue Variance", "Budget Attainment %"], ("dim_date","month",["Net Revenue","Revenue Budget"]), ("dim_branch","branch",["Revenue Variance"])),
    ("Inventory Intelligence", ["Ending Stock Value", "Low Stock Positions", "Inventory Turnover", "Zero Stock Positions"], ("dim_product","category",["Ending Stock Value"]), ("dim_branch","branch",["Low Stock Positions"])),
    ("Customer Analytics", ["Active Customers", "Repeat Customers", "Repeat Customer %", "Revenue per Customer"], ("dim_date","month",["Active Customers"]), ("dim_customer","segment",["Net Revenue"])),
    ("Forecasting & Scenarios", ["Trailing 3M Revenue Baseline", "Scenario Revenue", "Scenario Revenue Delta"], ("dim_date","month",["Net Revenue"]), ("dim_branch","branch",["Scenario Revenue","Trailing 3M Revenue Baseline"])),
    ("Business Insights", ["Revenue Variance", "Gross Margin %", "Operating Profit", "Low Stock Positions"], ("dim_date","month",["Revenue Variance"]), ("dim_product","category",["Gross Profit"])),
]

def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")

def schema(path):
    return SCHEMA + path + "/schema.json"

def field(table, name, kind):
    return {"field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}},
            "queryRef": f"{table}.{name}", "nativeQueryRef": name}

def visual(folder, index, visual_type, roles, x, y, w, h):
    name = f"v{index:02d}"
    query = {role: {"projections": specs} for role, specs in roles.items()}
    dump(folder/"visuals"/name/"visual.json", {
        "$schema": schema("item/report/definition/visualContainer/2.7.0"),
        "name": name, "position": {"x": x, "y": y, "width": w, "height": h, "z": index*1000, "tabOrder": index*1000},
        "visual": {"visualType": visual_type, "query": {"queryState": query}, "drillFilterOtherVisuals": True}
    })

def build(data_folder, destination):
    t = read()
    catalog = json.loads((ROOT/"powerbi/measure_catalog.json").read_text(encoding="utf-8"))
    measure_names = {m["name"] for m in catalog}
    model = {"name": "Model", "culture": "en-US", "defaultPowerBIDataSourceVersion": "powerBI_V3",
             "tables": [], "relationships": [], "expressions": [{
                 "name": "DataFolder", "kind": "m",
                 "expression": json.dumps(Path(data_folder).as_posix()) + ' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
             }]}
    for name, df in t.items():
        columns = []
        for c in df.columns:
            d = "dateTime" if c in ("date","month_start") else "int64" if df[c].dtype.kind in "iu" else "decimal" if df[c].dtype.kind == "f" else "string"
            col = {"name": c, "dataType": d, "sourceColumn": c, "summarizeBy": "none"}
            if d == "dateTime":
                col["formatString"] = "yyyy-MM-dd"
            if name == "dim_date" and c == "date":
                col["isKey"] = True
            columns.append(col)
        table = {"name": name, "columns": columns, "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": (ROOT/"powerbi"/f"{name}.pq").read_text(encoding="utf-8").splitlines()}}]}
        if name == "dim_date":
            table["dataCategory"] = "Time"
        if name == "fact_sales":
            table["measures"] = [{"name": m["name"], "expression": m["expression"], "formatString": m["format"], "displayFolder": m["folder"]} for m in catalog]
        model["tables"].append(table)
    model["tables"].append({"name": "scenario", "columns": [{"name": "change", "dataType": "double", "sourceColumn": "change", "summarizeBy": "none", "formatString": "0%"}], "partitions": [{"name": "scenario", "mode": "import", "source": {"type": "m", "expression": "#table(type table [change=number], {{-0.2},{-0.1},{0},{0.1},{0.2}})"}}]})
    for fact, dims in [("fact_sales", ["dim_date","dim_branch","dim_product","dim_customer"]), ("fact_finance", ["dim_date","dim_branch"]), ("fact_inventory", ["dim_date","dim_branch","dim_product"])]:
        for dim in dims:
            key = {"dim_date":"date","dim_branch":"branch_id","dim_product":"product_id","dim_customer":"customer_id"}[dim]
            model["relationships"].append({"name": f"{fact}_{dim}", "fromTable": fact, "fromColumn": key, "toTable": dim, "toColumn": key, "fromCardinality":"many","toCardinality":"one","crossFilteringBehavior":"oneDirection"})
    model["annotations"] = [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]
    sm = destination/"ProfitIQ.SemanticModel"
    rep = destination/"ProfitIQ.Report"
    definition = rep/"definition"
    dump(destination/"ProfitIQ.pbip", {"$schema": schema("pbip/pbipProperties/1.0.0"), "version":"1.0", "artifacts":[{"report":{"path":"ProfitIQ.Report"}}], "settings":{"enableAutoRecovery":True}})
    dump(sm/"definition.pbism", {"$schema": schema("item/semanticModel/definitionProperties/1.0.0"), "version":"1.0", "settings":{}})
    dump(sm/"model.bim", {"name":"ProfitIQ","compatibilityLevel":1600,"model":model})
    dump(rep/"definition.pbir", {"$schema":schema("item/report/definitionProperties/2.0.0"),"version":"4.0","datasetReference":{"byPath":{"path":"../ProfitIQ.SemanticModel"}}})
    dump(definition/"version.json", {"$schema":schema("item/report/definition/versionMetadata/1.0.0"),"version":"2.0.0"})
    dump(definition/"report.json", {"$schema":schema("item/report/definition/report/3.0.0"),"themeCollection":{}})
    page_names = []
    for j, (label, cards, left, right) in enumerate(PAGES, 1):
        page = f"page{j:02d}"
        page_names.append(page)
        folder = definition/"pages"/page
        dump(folder/"page.json", {"$schema":schema("item/report/definition/page/2.0.0"),"name":page,"displayName":label,"displayOption":"FitToPage","height":720,"width":1280})
        for i, measure in enumerate(cards):
            assert measure in measure_names
            visual(folder, i, "card", {"Values":[field("fact_sales", measure, "Measure")]}, 24+i*310, 24, 290, 114)
        for i, (table, col, measures) in enumerate([left,right], 4):
            assert col in t[table].columns and set(measures) <= measure_names
            group = field(table,col,"Column")
            group["active"] = True
            visual(folder, i, "lineChart" if i==4 and table=="dim_date" else "clusteredBarChart",
                   {"Category":[group],"Y":[field("fact_sales",m,"Measure") for m in measures]},
                   24+(i-4)*628, 268, 604, 428)
        for i, (table, col) in enumerate([("dim_date","year"),("dim_date","month"),("dim_branch","branch")]+([("scenario","change")] if j==7 else []), 6):
            group = field(table,col,"Column")
            group["active"]=True
            visual(folder,i,"slicer",{"Values":[group]},24+(i-6)*310, 154, 290, 100)
    dump(definition/"pages"/"pages.json", {"$schema":schema("item/report/definition/pagesMetadata/1.0.0"),"pageOrder":page_names,"activePageName":page_names[0]})
    print(f"Generated {len(model['tables'])} tables, {len(model['relationships'])} relationships, {len(catalog)} measures, {len(page_names)} pages and {len(list(definition.rglob('visual.json')))} visuals.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-folder", default="C:/ProfitIQ/data", help="Absolute Windows path to extracted data folder")
    parser.add_argument("--output", type=Path, default=ROOT/"native")
    args = parser.parse_args()
    build(args.data_folder, args.output)
