import os, tempfile, unittest
from audit_year import audit

def write(root, side, rows):
    d = os.path.join(root, "xauusd", "m1", side, "2010"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"xauusd_{side}_m1_2010_01.csv"), "w") as f:
        f.write("\n".join(",".join(map(str, r)) for r in rows) + "\n")

T0 = 1262304000000
class TestAudit(unittest.TestCase):
    def test_clean_month_passes(self):
        with tempfile.TemporaryDirectory() as r:
            write(r, "bid", [(T0 + i * 60000, 10, 11, 9, 10.5) for i in range(5)])
            write(r, "ask", [(T0 + i * 60000, 10.2, 11.2, 9.2, 10.7) for i in range(5)])
            self.assertEqual(audit(r, 2010)["problems"], [])
    def test_impossible_candle_flagged(self):
        with tempfile.TemporaryDirectory() as r:
            write(r, "bid", [(T0, 10, 9, 11, 10)])
            write(r, "ask", [(T0, 10.2, 11, 9, 10.2)])
            self.assertTrue(any("impossible" in p for p in audit(r, 2010)["problems"]))
    def test_ask_below_bid_flagged(self):
        with tempfile.TemporaryDirectory() as r:
            write(r, "bid", [(T0, 10, 11, 9, 10.5)])
            write(r, "ask", [(T0, 10, 11, 9, 10.0)])
            self.assertTrue(any("ask closed below bid" in p for p in audit(r, 2010)["problems"]))
    def test_row_outside_month_flagged(self):
        with tempfile.TemporaryDirectory() as r:
            write(r, "bid", [(T0 - 60000, 10, 11, 9, 10.5)])
            write(r, "ask", [(T0 - 60000, 10.2, 11.2, 9.2, 10.7)])
            self.assertTrue(any("outside the month" in p for p in audit(r, 2010)["problems"]))
if __name__ == "__main__": unittest.main()
