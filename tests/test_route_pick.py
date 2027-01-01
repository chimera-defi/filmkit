import unittest
from unittest import mock

from filmkit.gen import route


class Pick(unittest.TestCase):
    def test_video_is_priced_at_the_length_that_would_be_requested(self):
        m = lambda name, d, cost: {"model": name, "quality": 5, "secs": 1, "durations": [d], "cost": cost, "unit": "per second"}
        with mock.patch.object(route, "_DB", {"video": [m("long", 8, .10), m("short", 6, .12)]}):
            self.assertEqual(route.pick("video", seconds=4)["model"], "short")

    def test_clip_plan_rejects_bad_model_pins(self):
        for bad in (123, 0, False, [], {}, "seedance-2.5@720p\nFORGED\tveo3.1-fast\t0.0\t", "seedance-2.5@", "seedance-2.5@720p\rx"):
            with self.subTest(bad=bad), self.assertRaises((ValueError, LookupError)):
                route.clip_plan({"clip": {"model": bad}}, {"clips": {"model": "veo3.1-fast"}})
        self.assertEqual(route.clip_plan({"clip": {"model": "seedance-2.5@720p"}})[0]["model"], "seedance-2.5@720p")

    def test_video_pick_matches_video_plan_for_a_five_second_shot(self):
        m, secs, _ = route.video_plan(5)
        p = route.pick("video", 4.0, seconds=5)
        self.assertEqual((p["model"], route.fit_seconds(p, 5)), (m["model"], secs))

    def test_empty_allowlist_allows_nothing(self):
        for name, fn in (("pick", lambda: route.pick("video", allow=set())),
                         ("video_plan", lambda: route.video_plan(4, allow=set()))):
            with self.subTest(fn=name), self.assertRaises(LookupError):
                fn()


if __name__ == "__main__":
    unittest.main()
