"""Static checks for generated native sources, not a Power BI runtime test."""
import json
import tempfile
import unittest
from pathlib import Path
from src.build_pbip import build

class PBIPTest(unittest.TestCase):
    def test_generated_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build("C:/ProfitIQ/data", root)
            def load(path):
                return json.loads(path.read_text(encoding="utf-8"))
            project = load(root/"ProfitIQ.pbip")
            report = root/project["artifacts"][0]["report"]["path"]
            link = load(report/"definition.pbir")["datasetReference"]["byPath"]["path"]
            model = load(report/link/"model.bim")["model"]
            tables = {t["name"]: t for t in model["tables"]}
            self.assertEqual(len(tables), 8)
            self.assertEqual(len(model["relationships"]), 9)
            self.assertEqual(len(tables["fact_sales"]["measures"]), 56)
            for table in tables.values():
                names = [v["name"].casefold() for v in table["columns"] + table.get("measures", [])]
                self.assertEqual(len(names), len(set(names)), f"Duplicate case-insensitive model names in {table['name']}")
            for r in model["relationships"]:
                for direction in ("from","to"):
                    self.assertIn(r[direction+"Column"], {c["name"] for c in tables[r[direction+"Table"]]["columns"]})
            definition = report/"definition"
            pages = load(definition/"pages/pages.json")["pageOrder"]
            self.assertEqual(len(pages),8)
            for page in pages:
                folder = definition/"pages"/page
                page_meta = load(folder/"page.json")
                self.assertEqual(page_meta["name"],page)
                visuals = list(folder.glob("visuals/*/visual.json"))
                self.assertEqual(len(visuals),9)
                for v in visuals:
                    item = load(v)
                    self.assertEqual(item["name"],v.parent.name)
                    p = item["position"]
                    self.assertLessEqual(p["x"]+p["width"],page_meta["width"])
                    self.assertLessEqual(p["y"]+p["height"],page_meta["height"])
                    for role in item["visual"]["query"]["queryState"].values():
                        for projection in role["projections"]:
                            kind, expression = next(iter(projection["field"].items()))
                            table = tables[expression["Expression"]["SourceRef"]["Entity"]]
                            self.assertIn(expression["Property"], {x["name"] for x in table["measures" if kind=="Measure" else "columns"]})

if __name__ == "__main__":
    unittest.main()
