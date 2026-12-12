import unittest
from portfolio import initial, enter, mark

class PaperExecutionTests(unittest.TestCase):
    def setUp(self):
        self.p = initial()["early"]
        self.event = dict(id="test", status="VERIFIED_ENTRY", timestamp=1000,
                          symbol="TEST", stop_eur=90, target_eur=110)
        self.quote = dict(timestamp=1900, ask_eur=100)

    def test_five_independent_accounts(self):
        accounts = initial()
        self.assertEqual(len(accounts), 5)
        self.assertTrue(all(p["cash_eur"] == 1000 for p in accounts.values()))
        accounts["early"]["cash_eur"] = 0
        self.assertEqual(accounts["trend"]["cash_eur"], 1000)

    def test_no_same_time_or_stale_fill(self):
        for timestamp in (999, 1000, 4601):
            self.assertFalse(enter(self.p, self.event, dict(self.quote, timestamp=timestamp)))
        self.assertEqual(self.p["cash_eur"], 1000)

    def test_research_is_not_entry(self):
        self.assertFalse(enter(self.p, dict(self.event, status="UNCONFIRMED_RESEARCH"), self.quote))

    def test_duplicate_and_roundtrip_cost(self):
        self.assertTrue(enter(self.p, self.event, self.quote))
        self.assertFalse(enter(self.p, self.event, self.quote))
        self.assertFalse(mark(self.p, "TEST", dict(timestamp=1900, bid_eur=110)))
        self.assertTrue(mark(self.p, "TEST", dict(timestamp=1900+72*3600, bid_eur=100)))
        self.assertLess(self.p["cash_eur"], 1000)
        self.assertLess(self.p["closed"][0]["net_eur"], 0)
        self.assertFalse(enter(self.p, self.event, self.quote))
