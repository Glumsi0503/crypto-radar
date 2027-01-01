import unittest
from quote_guard import validate_quote, budget

class QuoteGuardTests(unittest.TestCase):
    def test_quote(self):
        q=dict(symbol="DOTEUR",currency="EUR",venue="Kraken",timestamp_ms=1000,bid=.5,ask=.51,kind="observed_bid_ask")
        self.assertTrue(validate_quote(q,999,1001,"DOTEUR"))
        self.assertFalse(validate_quote(q,1000,1001,"DOTEUR"))
        self.assertFalse(validate_quote(q,999,32000,"DOTEUR"))
        self.assertFalse(validate_quote(dict(q,kind="OHLC"),999,1001,"DOTEUR"))
    def test_budget(self):
        self.assertAlmostEqual(budget(1000,1000),5/.037)
        self.assertAlmostEqual(budget(1100,1000),5.5/.037)
        self.assertEqual(budget(1000,10),10)
        self.assertLess(budget(900,900),budget(1000,1000))
