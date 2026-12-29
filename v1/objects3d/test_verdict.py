import math
import unittest

import verdict as V


def scene(seed, frame, own, free=1.0, far=0.0, found=True, at=1.0, visible=20):
    return dict(seed=seed, frame=frame, free=free, case=dict(own=own), objects=[dict(visible=visible, at=at, found=found, case=far)])


def result(clear, contact=0, **k):
    return dict(dict(ahead=True, case="all6", contact=contact, budget="case", clear=clear, rows=dict(fit=[], early1=[], early2=[])), **k)


class Labels(unittest.TestCase):
    def test_mirror_images_are_one_case(self):
        a, b = result([], sign=1, turn=1, yaw_sign=-1), result([], sign=1, turn=-1, yaw_sign=1)
        self.assertEqual(V.label(a), V.label(b))
        self.assertNotEqual(V.label(a), V.label(result([], sign=1, turn=1, yaw_sign=1)))
        self.assertNotEqual(V.label(result([], sign=1)), V.label(result([], sign=-1)))


class Bars(unittest.TestCase):
    def test_false_clear_at_the_limit(self):
        q = [scene(s, 40, 1.2 if s < 2 else 1.0) for s in range(100)]
        self.assertTrue(V.new_bars([result(q)], "case")[0]["met"])
        q[5] = scene(5, 40, 1.2)
        self.assertFalse(V.new_bars([result(q)], "case")[0]["met"])

    def test_missing_counts_and_young_does_not(self):
        self.assertEqual(V.bad_objects(scene(0, 30, 1, found=False), "case", True), (1, 1))
        self.assertEqual(V.bad_objects(scene(0, 30, 1, found=False, visible=5), "case", True), (0, 0))
        self.assertEqual(V.bad_objects(scene(0, 30, 1, far=0.2, at=math.inf), "case", True), (0, 0))
        self.assertEqual(V.bad_objects(scene(0, 30, 1, far=0.2, at=math.inf), "case", False), (1, 1))

    def test_nothing_counted_is_not_met(self):
        self.assertFalse(V.line("x", 0, 0, 0.05)["met"])


class Contact(unittest.TestCase):
    def pair(self, old, new, n=100):
        a, b = ([scene(s, f, 1.2 if s in bad else 1.0) for s in range(n) for f in (30, 35, 40)] for bad in (old, new))
        return V.compare([result(a)], [result(b)], "case", True)[0]

    def test_margin_is_one_percent_net(self):
        self.assertTrue(self.pair({1}, {1, 2})["ok"])
        self.assertFalse(self.pair({1}, {1, 2, 3})["ok"])

    def test_swaps_are_shown(self):
        r = self.pair({1, 2}, {3, 4})
        self.assertEqual((r["net"], r["only_old"], r["only_new"], r["ok"]), (0, [1, 2], [3, 4], True))

    def test_beside_each_moment_by_itself(self):
        a = [scene(s, f, 1.0, at=math.inf) for s in range(100) for f in (10, 15)]
        b = [scene(s, f, 1.0, at=math.inf, far=0.2 if (s, f) in ((1, 10), (2, 15)) else 0.0) for s in range(100) for f in (10, 15)]
        r = [x for x in V.compare([result(a)], [result(b)], "case", False) if x["what"] == "missing or too far"]
        self.assertEqual([(x["at"], x["net"], x["ok"]) for x in r], [("frame 10", 1, True), ("frame 15", 1, True), ("any", 2, None)])

    def test_a_scene_twice_is_refused(self):
        with self.assertRaises(AssertionError):
            V.compare([result([scene(0, 30, 1)] * 2)], [result([scene(0, 30, 1)] * 2)], "case", True)

    def test_other_scenes_are_refused(self):
        with self.assertRaises(AssertionError):
            V.compare([result([scene(0, 30, 1)])], [result([scene(1, 30, 1)])], "case", True)


if __name__ == "__main__":
    unittest.main()
