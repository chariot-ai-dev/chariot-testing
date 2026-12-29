"""python3 -m unittest discover -s v1/objects3d"""
import json
import math
import os
import tempfile
import unittest

import numpy as np

import truth as T


def box(**k):
    return dict(dict(label="poles", source="carla_env", cx=0.0, cy=3.0, cz=1.0, yaw=0.0, hx=0.1, hy=0.1, hz=1.0), **k)


def cloud(cx, cy, n=50, sx=0.05, sy=0.05, z=(0.2, 1.8)):
    g = np.linspace(-1, 1, n)
    return np.stack([cx + sx * g, cy + sy * g[::-1], np.linspace(*z, n)], 1)


FLAT = np.array([[x, 0.0, 0.0, 0.0] for x in range(-10, 11)], float)


class Eligible(unittest.TestCase):
    def test_ground_is_local_not_the_median(self):
        hill = np.array([[0, 0, 0, 0], [50, 0, 5, 0], [100, 0, 10, 0]], float)
        got = T.eligible([box(cx=0, cz=1), box(cx=100, cz=11), box(cx=100, cz=6)], hill)
        self.assertEqual([(b["cx"], b["cz"]) for b in got], [(0, 1), (100, 11)])
        self.assertAlmostEqual(got[1]["z0"], 0.0)
        self.assertAlmostEqual(got[1]["z1"], 2.0)

    def test_range_and_height_limits(self):
        self.assertEqual(T.eligible([box(cy=8.1)], FLAT), [])
        self.assertEqual(len(T.eligible([box(cy=8.0)], FLAT)), 1)
        self.assertEqual(T.eligible([box(cz=5.0)], FLAT), [])

    def test_recorded_vehicle_stands_on_the_ground(self):
        b, = T.eligible([box(label="vehicle", source="record_env", cz=-7.0, hz=0.75)], FLAT)
        self.assertEqual((b["z0"], b["z1"]), (0.0, 1.5))


class Visible(unittest.TestCase):
    def run_one(self, boxes, pts, tag=6, **k):
        return T.visible_targets(T.eligible(boxes, FLAT), pts, np.full(len(pts), tag), np.arange(len(pts)) % 5, **k)

    def test_lamp_with_an_arm_is_placed_at_its_post(self):
        lamp = box(cx=1.8, hx=1.9, cz=4.0, hz=4.0)
        t, n = self.run_one([lamp], cloud(0.0, 3.0))
        self.assertAlmostEqual(t[0]["x"], 0.0, places=2)
        self.assertGreater(t[0]["box_offset"], 1.7)
        self.assertEqual((n["visible"], t[0]["n_frames"]), (1, 5))

    def test_parts_of_one_post_count_once(self):
        t, n = T.visible_targets(T.eligible([box(), box(label="trafficsigns")], FLAT),
                                 np.r_[cloud(0, 3), cloud(0, 3)], np.r_[np.full(50, 6), np.full(50, 8)], np.zeros(100))
        self.assertEqual(t[0]["labels"], ["poles", "trafficsigns"])
        self.assertEqual((n["visible"], n["duplicate"]), (1, 1))

    def test_another_class_in_the_box_does_not_make_it_visible(self):
        t, n = self.run_one([box()], cloud(0, 3), tag=9)
        self.assertEqual((t, n["no_points"]), ([], 1))

    def test_counts_add_up(self):
        bs = [box(), box(cx=4), box(cx=-4)]
        _, n = self.run_one(bs, np.r_[cloud(0, 3), cloud(4, 3, n=5)])
        self.assertEqual(n, dict(eligible=3, no_points=1, few_points=1, duplicate=0, visible=1))

    def test_extent_follows_the_box_axes(self):
        yaw = math.radians(30)
        a = np.linspace(-1, 1, 201)
        pts = np.stack([a * math.cos(yaw), 3 + a * math.sin(yaw), np.full(201, .5)], 1)
        t, _ = self.run_one([box(label="static", yaw=yaw, hx=1, hy=.2)], pts, tag=20)
        self.assertAlmostEqual(t[0]["long"], 1.8, places=2)
        self.assertAlmostEqual(t[0]["short"], 0.0, places=6)


class Score(unittest.TestCase):
    def test_one_box_explains_one_target(self):
        t = [dict(x=0.0, y=0.0), dict(x=0.6, y=0.0)]
        self.assertEqual([m[:2] for m in T.match([[0.5, 0.0]], t)], [(0, 1)])
        self.assertEqual(len(T.match([[0.5, 0.0], [0.1, 0.0]], t)), 2)
        self.assertEqual(T.match([[5.0, 0.0]], t), [])
        self.assertEqual(T.match([], t), [])

    def test_empty_class_has_no_ratio(self):
        self.assertIsNone(T.rate(0, 0)["ratio"])

    def test_wilson(self):
        r = T.rate(2, 15)
        self.assertAlmostEqual(r["low"], 0.037, places=3)
        self.assertAlmostEqual(r["high"], 0.379, places=3)


class RecallAndPrecision(unittest.TestCase):
    def test_a_duplicate_box_costs_precision(self):
        """regression: runs/2026-12-29-percept-336879b-side-hull-baseline.md counted both boxes as right (1.0)"""
        r = T.score([(0.0, 0.1), (0.0, -0.2)], [dict(x=0.0, y=0.0)])
        self.assertEqual((r["recall"]["ratio"], r["precision"]["ratio"]), (1.0, 0.5))

    def test_a_box_near_two_targets_explains_one(self):
        r = T.score([(0.0, 0.0)], [dict(x=0.3, y=0.0), dict(x=-0.4, y=0.0)])
        self.assertEqual((r["recall"]["ratio"], r["precision"]["ratio"]), (0.5, 1.0))

    def test_nothing_found_has_no_precision(self):
        r = T.score([], [dict(x=0.0, y=0.0)])
        self.assertEqual(r["recall"]["ratio"], 0.0)
        self.assertIsNone(r["precision"]["ratio"])


class Frames(unittest.TestCase):
    def test_carla_is_mirrored(self):
        x, y, yaw = T.from_carla(1.0, 2.0, 90.0)
        self.assertEqual((x, y), (1.0, -2.0))
        self.assertAlmostEqual(yaw, -math.pi / 2)

    def test_mirrored_extents_become_positive(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with open(p, "w") as f:
                json.dump(dict(static=[box(hx=-0.05), box(label="fence")]), f)
            b, = T.load_static(p)
        self.assertEqual(b["hx"], 0.05)


class Split(unittest.TestCase):
    def test_towns_do_not_mix(self):
        a, b = T.recordings("tune"), T.recordings("held_out")
        self.assertTrue(a and b)
        self.assertFalse(set(a) & set(b) or set(a.values()) & set(b.values()))

    def test_a_town_on_both_sides_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            with open(p, "w") as f:
                json.dump(dict(tune=dict(towns=["A"], recordings={}), held_out=dict(towns=["A"], recordings={})), f)
            with self.assertRaises(ValueError):
                T.recordings("tune", p)


if __name__ == "__main__":
    unittest.main()
