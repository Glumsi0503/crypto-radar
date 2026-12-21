import datetime as dt
import unittest
from research.offensive_candidates import scan
NOW=dt.datetime(2026,12,21,6,tzinfo=dt.timezone.utc)
def stamp(minutes):return (NOW-dt.timedelta(minutes=minutes)).isoformat()
def row(symbol,venue,gain=0.5,price=10,volume=1.5):
    return {"symbol":symbol,"venue":venue,"status":"ok","data":{"valid":True,"candle_start_utc":stamp(15),"change_percent":gain,"volume_multiplier":volume,"spot_quote_volume_usdt":60000,"spot_close_usdt":price}}
def report(rows,minutes=1):return {"generated_at_utc":stamp(minutes),"sources":rows}
def derivatives(minutes=1):return {"generated_at_utc":stamp(1),"records":[{"coin":"SOL","status":"ok","oi_change_4h_percent":3,"funding_rate_percent":-0.01,"funding_timestamp_utc":stamp(minutes),"oi_timestamp_utc":stamp(minutes)}]}
class TestOffensive(unittest.TestCase):
    def setUp(self):
        self.rows=[row("SOLUSDT","a"),row("SOLUSDT","b"),row("BTCUSDT","a",0.1),row("BTCUSDT","b",0.1)]
    def test_E_F(self):
        result,status=scan(report(self.rows),derivatives(),NOW)
        self.assertEqual(status,"ok")
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["variants"],["E","F"])
        self.assertFalse(result[0]["bitvavo_de_verified"])
        self.assertEqual(result[0]["status"],"WATCHLIST_NO_FILL")
    def test_stale_source(self):
        self.assertEqual(scan(report(self.rows,41),None,NOW),([],"stale_source"))
    def test_duplicate_venue(self):
        self.assertEqual(scan(report([self.rows[0]]*2),None,NOW)[0],[])
    def test_price_disagreement(self):
        self.assertEqual(scan(report([self.rows[0],row("SOLUSDT","b",price=11)]),None,NOW)[0],[])
    def test_stale_derivative(self):
        self.assertEqual(scan(report(self.rows),derivatives(31),NOW)[0][0]["variants"],["E"])
    def test_missing_btc(self):
        self.assertEqual(scan(report(self.rows[:2]),derivatives(),NOW)[0][0]["variants"],["E"])
    def test_low_volume(self):
        self.assertEqual(scan(report([self.rows[0],row("SOLUSDT","b",volume=1.2)]),None,NOW)[0],[])
if __name__=="__main__":unittest.main()
