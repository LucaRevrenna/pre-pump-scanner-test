import unittest
from datetime import datetime, timezone
from portfolio import update
from schedule42 import plan


class Tests(unittest.TestCase):
    def test_schedule(self):
        self.assertIn(
            "postmarket",
            plan(
                "schedule",
                "0 19,20 * * 1-5",
                datetime(2026, 12, 14, 20, tzinfo=timezone.utc),
            ),
        )
        self.assertIn(
            "run",
            plan(
                "schedule",
                "7 6,7,21,22 * * 1-5",
                datetime(2026, 12, 14, 7, tzinfo=timezone.utc),
            ),
        )

    def test_books(self):
        h = {"symbol": "ABC", "proposed": "2026-12-14T10:00:00+00:00"}
        t = "2026-12-14T11:00:00+00:00"
        q = {"ABC": {"time": t, "eur": 10}}
        s = update({}, q, [h], t)
        self.assertEqual(len(s["books"]), 11)
        self.assertEqual(s["books"]["F"]["open"]["ABC"]["rule"]["trail"], 10)
        self.assertIsNone(s["books"]["A"]["open"]["ABC"]["rule"]["trail"])
        self.assertFalse(s["books"]["I"]["open"])
        t = "2026-12-14T12:00:00+00:00"
        update(s, {"ABC": {"time": t, "eur": 15}}, [], t)
        t = "2026-12-14T13:00:00+00:00"
        update(s, {"ABC": {"time": t, "eur": 13}}, [], t)
        self.assertEqual(s["books"]["F"]["closed"][0]["reason"], "Stop")
        self.assertIn("ABC", s["books"]["J"]["open"])


if __name__ == "__main__":
    unittest.main()
