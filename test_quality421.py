import unittest
import pandas as pd
import numpy as np
from quality421 import checked, surge


class Quality(unittest.TestCase):
    def bars(self, prices):
        p = np.array(prices, dtype=float)
        return pd.DataFrame(
            dict(
                Open=p, High=p, Low=p, Close=p, Volume=1000000, **{"Stock Splits": 0.0}
            ),
            index=pd.date_range("2025-01-01", periods=len(p)),
        )

    def test_extreme(self):
        self.assertEqual(
            surge(self.bars([1] * 20 + [210]))["quality_status"], "quarantine"
        )

    def test_gradual(self):
        self.assertEqual(
            surge(self.bars(np.linspace(10, 16, 21)))["quality_status"], "screened"
        )

    def test_split(self):
        d = self.bars(np.linspace(10, 16, 21))
        d.iloc[-2, -1] = 0.1
        self.assertEqual(surge(d)["quality_status"], "quarantine")

    def test_nan(self):
        with self.assertRaises(ValueError):
            checked(self.bars([1, float("nan")]))

    def test_zero(self):
        with self.assertRaises(ValueError):
            checked(self.bars([1, 0]))

    def test_duplicate(self):
        d = self.bars([1, 2])
        d.index = [d.index[0]] * 2
        with self.assertRaises(ValueError):
            checked(d)


if __name__ == "__main__":
    unittest.main()
