import unittest
from early_warning import precursor, forward_labels
from engine import evaluate, replay
def sample(n=400):
    return [[i*900000,100,101,99,100,100000] for i in range(n)]
class TestResearch(unittest.TestCase):
    def test_short(self):
        self.assertIsNone(precursor(sample(20)))
    def test_gap(self):
        b=sample(70); b[30][0]+=1
        self.assertIsNone(precursor(b))
    def test_flat(self):
        self.assertFalse(precursor(sample())["early_warning"])
        self.assertFalse(evaluate(sample())["early"])
    def test_forward(self):
        b=sample()
        self.assertEqual(forward_labels(b,65)["1"]["close_net"],-.007)
        self.assertEqual(forward_labels(b,399),{})
    def test_no_trades(self):
        self.assertTrue(all(x["n"]==0 for x in replay(sample()).values()))
if __name__=="__main__":unittest.main()
