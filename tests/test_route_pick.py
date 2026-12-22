import unittest
from unittest import mock

from filmkit.gen import route


class Pick(unittest.TestCase):
    def test_video_is_priced_at_the_length_that_would_be_requested(self):
        m = lambda name, d, cost: {"model": name, "quality": 5, "secs": 1, "durations": [d], "cost": cost, "unit": "per second"}
        with mock.patch.object(route, "_DB", {"video": [m("long", 8, .10), m("short", 6, .12)]}):
            self.assertEqual(route.pick("video", seconds=4)["model"], "short")


if __name__ == "__main__":
    unittest.main()
