"""Paper-only quote validation and risk sizing; isolated from legacy ledger."""
import math
import unittest

RULE_VERSION = "2026-12-29-no-bitvavo-v1"
SIDE_COST = 0.0035

def validate_quote(q, trigger_ms, now_ms, max_age_ms=60000):
    """Require observed EUR spot bid/ask and sizes; never accept OHLC."""
    try:
        if q["kind"] != "spot_orderbook" or q["currency"] != "EUR":
            return False
        if not q["venue"] or not q["instrument"]:
            return False
        t = q["timestamp_ms"]
        if not trigger_ms < t <= now_ms or now_ms-t > max_age_ms:
            return False
        b,a,bs,az = (float(q[k]) for k in ("bid","ask","bid_size","ask_size"))
        return all(math.isfinite(x) and x>0 for x in (b,a,bs,az)) and b<=a
    except (KeyError, TypeError, ValueError):
        return False

def entry_size(equity, cash, ask, ask_size, open_count, side_cost=SIDE_COST):
    """Risk includes both sides' costs at a 3% stop; gaps can exceed budget."""
    if open_count>=3:
        return 0.0
    if not all(math.isfinite(x) and x>0 for x in (equity,cash,ask,ask_size)):
        return 0.0
    loss_per_unit=ask*((1+side_cost)-.97*(1-side_cost))
    return min(.005*equity/loss_per_unit,cash/(ask*(1+side_cost)),ask_size)

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.q=dict(kind="spot_orderbook",currency="EUR",venue="test",
                    instrument="TEST/EUR",timestamp_ms=1001,bid=99,ask=100,
                    bid_size=10,ask_size=10)
    def test_quote(self):
        self.assertTrue(validate_quote(self.q,1000,1002))
        self.assertFalse(validate_quote(self.q,1001,1002))
        self.assertFalse(validate_quote(self.q,1000,70002))
        self.assertFalse(validate_quote(dict(self.q,kind="OHLC"),1000,1002))
        self.assertFalse(validate_quote(dict(self.q,bid=101),1000,1002))
        self.assertFalse(validate_quote(dict(self.q,currency="USDT"),1000,1002))
    def test_risk(self):
        q=entry_size(1000,1000,100,10,0)
        self.assertAlmostEqual(q*100*(1+SIDE_COST-.97*(1-SIDE_COST)),5)
        self.assertAlmostEqual(entry_size(1100,1100,100,10,0),q*1.1)
        self.assertAlmostEqual(entry_size(900,900,100,10,0),q*.9)
        self.assertEqual(entry_size(1000,1000,100,10,3),0)
        self.assertEqual(entry_size(1000,1000,100,.01,0),.01)

if __name__=="__main__":
    unittest.main()
