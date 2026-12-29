import unittest
from datetime import datetime, timezone
from research.paper_entry_gate import proposal

class PaperGateTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,29,12,1,tzinfo=timezone.utc)
        self.c={"id":"test","variant":"E","asset_id":"test-asset","venues":["test-venue"],"detected_at_utc":"2026-12-29T12:00:00+00:00","bitvavo_de_verified":False}
        self.q={"validated":True,"currency":"EUR","asset_id":"test-asset","venue":"test-venue","observed_at_utc":"2026-12-29T12:00:30+00:00","bid":99.9,"ask":100}
    def run_gate(self, seen=(), count=0):
        return proposal(self.c,self.q,self.now,1000,1000,count,seen)
    def test_no_bitvavo_gate(self):
        p=self.run_gate()
        self.assertIsNotNone(p)
        self.assertAlmostEqual(p["nominal_eur"],5/.037)
        self.assertEqual(p["status"],"PROPOSAL_ONLY")
    def test_duplicate(self):
        self.assertIsNone(self.run_gate(["test:E"]))
    def test_position_limit(self):
        self.assertIsNone(self.run_gate(count=3))
    def test_pretrigger(self):
        self.q["observed_at_utc"]="2026-12-29T11:59:59+00:00"
        self.assertIsNone(self.run_gate())
    def test_bad_identity(self):
        self.q["asset_id"]="other"
        self.assertIsNone(self.run_gate())
    def test_nan(self):
        self.q["ask"]=float("nan")
        self.assertIsNone(self.run_gate())
    def test_unverified(self):
        self.q["validated"]=False
        self.assertIsNone(self.run_gate())
