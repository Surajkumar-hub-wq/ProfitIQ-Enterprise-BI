"""Replacement coverage for the retired HTML preview, plus financial reconciliation."""
import math
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest
from src.dashboard import PAGES, load_data, summarize, scenario

ROOT = Path(__file__).resolve().parents[1]


class DashboardMetricsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()

    def test_full_totals(self):
        m = summarize(self.data).metrics
        for name, value in {"net": 652984992.69, "gp": 193930689.26,
                            "opex": 69214758.86, "op": 124715930.40,
                            "budget": 418447202.16, "orders": 120000, "active": 8000}.items():
            self.assertAlmostEqual(m[name], value, places=2)

    def test_all_scopes(self):
        for year in ("All", "2024", "2025", "2026"):
            for branch in range(9):
                with self.subTest(year=year, branch=branch):
                    r = summarize(self.data, year, branch)
                    m = r.metrics
                    for v in m.values():
                        if isinstance(v, (float, int)):
                            self.assertTrue(math.isfinite(v))
                    self.assertAlmostEqual(m["net"], r.monthly.net_sales.sum(), places=2)
                    self.assertAlmostEqual(m["gp"], r.products.gross_profit.sum(), places=2)
                    self.assertAlmostEqual(m["budget"], r.monthly.revenue_budget.sum(), places=2)
                    self.assertAlmostEqual(m["op"], r.branches.operating_profit.sum(), places=2)
                    self.assertAlmostEqual(m["stock"], r.stock_categories.ending_value.sum(), places=2)
                    self.assertEqual(m["low"], len(r.low_stock))
                    self.assertAlmostEqual(m["baseline"], r.monthly.net_sales.tail(3).mean(), places=2)
                    self.assertLessEqual(m["repeat"], m["active"])
                    self.assertAlmostEqual(m["net"], m["gross"]-m["discount"]-m["refund"], delta=3)
                    self.assertAlmostEqual(m["op"], m["gp"]-m["opex"], places=2)

    def test_scenario(self):
        for change in (-20, 0, 20):
            projection, delta = scenario(100, change)
            self.assertAlmostEqual(projection, 100+change)
            self.assertAlmostEqual(delta, change)
        self.assertEqual(scenario(None, 20), (None, None))


class DashboardAppTest(unittest.TestCase):
    def test_pages_filters_and_scenario(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        n = 0
        # Equivalent to the old preview's 288 page/filter combinations.
        for year in ("All", "2024", "2025", "2026"):
            for branch in range(9):
                at.sidebar.selectbox[0].set_value(year)
                at.sidebar.selectbox[1].set_value(branch)
                for page in PAGES:
                    at.sidebar.radio[0].set_value(page).run()
                    with self.subTest(year=year, branch=branch, page=page):
                        self.assertFalse(at.exception, [str(e) for e in at.exception])
                        self.assertEqual(at.title[0].value, page)
                        self.assertEqual(len(at.metric), 4)
                        self.assertTrue(at.get("plotly_chart"))
                        for metric in at.metric:
                            self.assertNotIn("nan", metric.value.lower())
                            self.assertNotIn("inf", metric.value.lower())
                        n += 1
        self.assertEqual(n, 288)
        at.sidebar.radio[0].set_value(PAGES[6]).run()
        before = at.metric[1].value
        at.slider[0].set_value(20).run()
        self.assertFalse(at.exception)
        self.assertNotEqual(before, at.metric[1].value)


if __name__ == "__main__":
    unittest.main()
