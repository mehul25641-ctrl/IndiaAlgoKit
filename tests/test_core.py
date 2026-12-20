import unittest
import pandas as pd
from indiaalgokit import indicators, nr4, risk_quantity
class Tests(unittest.TestCase):
    def test_risk(self):
        self.assertEqual(risk_quantity(100,95,1500),300)
    def test_indicators(self):
        d=pd.DataFrame({'timestamp':pd.date_range('2026-01-01',periods=20,freq='min'),'close':range(100,120),'high':range(101,121),'low':range(99,119),'volume':100})
        out=indicators(d)
        self.assertEqual(out.rsi.iloc[-1],100)
        self.assertEqual(out.vwap.iloc[-1],109.5)
        self.assertTrue(nr4(d).iloc[-1])
