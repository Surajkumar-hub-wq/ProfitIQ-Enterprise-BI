import unittest
from src.validate import read, check
class TestQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.t=read()
    def test_valid(self): self.assertEqual(check(self.t)['rows']['fact_sales'],120000)
    def test_corrupt_net(self):
        t={**self.t,'fact_sales':self.t['fact_sales'].copy()};t['fact_sales'].loc[0,'net_sales']+=100
        with self.assertRaisesRegex(ValueError,'net sales'): check(t)
    def test_duplicate(self):
        t={**self.t,'fact_sales':self.t['fact_sales'].copy()};t['fact_sales'].loc[1,'sale_id']=t['fact_sales'].loc[0,'sale_id']
        with self.assertRaisesRegex(ValueError,'duplicate'):check(t)
    def test_orphan(self):
        t={**self.t,'fact_sales':self.t['fact_sales'].copy()};t['fact_sales'].loc[0,'product_id']=999
        with self.assertRaisesRegex(ValueError,'orphan'):check(t)
    def test_stock(self):
        t={**self.t,'fact_inventory':self.t['fact_inventory'].copy()};t['fact_inventory'].loc[0,'ending_units']+=1
        with self.assertRaisesRegex(ValueError,'roll-forward'):check(t)
