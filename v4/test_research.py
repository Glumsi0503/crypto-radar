import unittest
from rotation import features
from scoring import rank, WEIGHTS
from engine import evaluate

class ResearchTests(unittest.TestCase):
    def test_future_publication(self):
        r={"gold":[{"observed_ms":100,"available_ms":300,"change_pct":1,"source":"test"}]}
        self.assertEqual(features(r,200)["gold"]["status"],"MISSING")
        self.assertEqual(features(r,300)["gold"]["status"],"FRESH_RESEARCH")
        self.assertEqual(features(r,3000000)["gold"]["status"],"HISTORICAL_RESEARCH_ONLY")
    def test_score_missing(self):
        r=rank({"volume":1})
        self.assertEqual(r["score"],20)
        self.assertEqual(r["status"],"WATCH_ONLY")
    def test_score_not_live(self):
        r=rank(dict.fromkeys(WEIGHTS,1))
        self.assertEqual(r["score"],100)
        self.assertFalse(r["live_entry"])
    def test_stale(self):
        b=[[i*900000,100,101,99,100,10000] for i in range(65)]
        self.assertEqual(evaluate(b,b,100*900000)["status"],"INVALID_OR_STALE")
