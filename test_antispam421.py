import unittest, os, datetime as dt
from unittest.mock import patch, Mock
from antispam421 import notify


class Guard(unittest.TestCase):
    def test_limit_duplicates_cooldown(self):
        with patch.dict(os.environ, {"NTFY_TOPIC": "test"}):
            data = {}
            send = Mock()
            now = dt.datetime.now(dt.timezone.utc)
            rows = [dict(symbol=str(i), rank=i, message=str(i)) for i in range(215)]
            self.assertEqual(len(notify(data, rows, now=now, send=send)), 3)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(notify(data, rows[-3:], now=now, send=send), [])
            self.assertEqual(
                len(notify(data, rows[-3:], now=now + dt.timedelta(days=1), send=send)),
                3,
            )
            self.assertEqual(
                len(notify(data, rows[-3:], channel="postmarket", now=now, send=send)),
                3,
            )

    def test_failure(self):
        with patch.dict(os.environ, {"NTFY_TOPIC": "test"}):
            data = {}
            send = Mock(side_effect=RuntimeError)
            with self.assertRaises(RuntimeError):
                notify(data, [dict(symbol="X", message="X")], send=send)
            self.assertEqual(data["notification_guard"], {})


if __name__ == "__main__":
    unittest.main()
