import unittest
from portfolio import update
from ml42 import fit


class Release(unittest.TestCase):
    def test_postmarket(self):
        h = {
            "symbol": "ABC",
            "proposed": "2026-12-14T20:00:00+00:00",
            "session": "2026-12-14",
            "postmarket": True,
        }
        t = "2026-12-14T20:30:00+00:00"
        q = {"ABC": {"time": t, "eur": 10, "regular": True, "session": "2026-12-14"}}
        s = update({}, q, [h], t)
        self.assertIn("ABC", s["books"]["I"]["open"])
        self.assertFalse(s["books"]["A"]["open"])
        t = "2026-12-15T15:00:00+00:00"
        update(
            s,
            {"ABC": {"time": t, "eur": 12, "regular": True, "session": "2026-12-15"}},
            [],
            t,
        )
        self.assertEqual(
            s["books"]["I"]["closed"][0]["reason"], "Uscita seduta successiva"
        )

    def test_ml_insufficient(self):
        self.assertEqual(fit([], "2026-12-14")[0], {})

    def test_config_snapshot(self):
        h = {"symbol": "ABC", "proposed": "2026-12-14T10:00:00+00:00"}
        t = "2026-12-14T11:00:00+00:00"
        s = update(
            {}, {"ABC": {"time": t, "eur": 10}}, [h], t, strategies={"A": {"trail": 20}}
        )
        self.assertEqual(s["books"]["A"]["open"]["ABC"]["rule"]["trail"], 20)


if __name__ == "__main__":
    unittest.main()
