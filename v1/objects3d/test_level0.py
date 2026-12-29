import math
import unittest

import numpy as np

import level0 as L
import scenes as S
import score_boxes as B

BOX = dict(kind="box", x=3.0, y=2.0, yaw=0.0, l=1.0, w=0.4, h=1.0, pair=0, id=1)
PATH = np.stack([np.arange(41) * 0.2, np.zeros(41), np.zeros(41)], 1)
SEEN = {1: dict(frames=41, frames4=41, bearing_deg=60.0), 2: dict(frames=41, frames4=41, bearing_deg=60.0)}


class Geometry(unittest.TestCase):
    def test_distance_and_gap(self):
        f = S.footprint(BOX)
        self.assertAlmostEqual(S.point_to_polygon([3.0, 0.0], f)[0], 1.8)
        self.assertEqual(S.point_to_polygon([3.0, 2.0], f)[0], 0.0)
        self.assertAlmostEqual(S.polygon_gap(f, S.footprint(dict(BOX, y=3.0))), 0.6)
        self.assertEqual(S.polygon_gap(f, S.footprint(dict(BOX, x=3.5))), 0.0)

    def test_drawn_edge_is_where_the_pinhole_puts_it(self):
        v = dict(pos=np.array([0, 0, 1.0]), R=S.rot(0.0, 0.0), f=100.0, w=200, h=200)
        lab = S.draw(v, (0.0, 0.0, 0.0), [dict(BOX, x=4.5, y=0.0, l=1.0, w=0.9, h=1.99)])     # near face at 4 m
        r, c = np.nonzero(lab)
        self.assertEqual((c.min(), c.max(), r.min(), r.max()), (89, 110, 75, 124))            # 88.75 to 111.25, 75.25 to 125: centres inside

    def test_the_nearer_object_hides_the_farther(self):
        v = dict(pos=np.array([0, 0, 1.0]), R=S.rot(0.0, 0.0), f=100.0, w=200, h=200)
        lab = S.draw(v, (0.0, 0.0, 0.0), [dict(BOX, x=6.0, y=0.0, l=1, w=1, id=1), dict(BOX, x=3.0, y=0.0, l=1, w=1, h=2.0, id=2)])
        self.assertEqual(set(np.unique(lab)), {0, 2})

    def test_scenes_repeat_and_keep_their_distance(self):
        for seed in range(1000, 1010):
            a, b = S.make_scene(seed), S.make_scene(seed)
            self.assertEqual(a["objects"], b["objects"])
            for o in a["objects"]:
                self.assertGreaterEqual(S.point_to_polygon(a["path"][:, :2], S.footprint(o)).min(), 1.0)


class Errors(unittest.TestCase):
    def test_heading_drift_is_what_it_says(self):
        p = L.believed_poses(PATH, 1, noise=0, heading=1.0)
        self.assertAlmostEqual(abs(math.degrees(p[25, 2])), 1.0)                              # 5 m
        self.assertTrue((p[0] == PATH[0]).all())

    def test_time_offset_uses_a_later_pose(self):
        self.assertAlmostEqual(L.believed_poses(PATH, 1, noise=0, dt=0.05)[10, 0] - PATH[10, 0], 0.05)

    def test_mount_and_pitch(self):
        a, b = S.rig("v4"), L.believed_views(S.rig("v4"), 3, mount=1.0, pitch=0.0)
        for x, y in zip(a, b):
            self.assertAlmostEqual(np.linalg.norm(x["pos"] - y["pos"]), 0.02)
            self.assertAlmostEqual(abs(math.degrees(math.atan2(x["R"][1, 0], x["R"][0, 0]) - math.atan2(y["R"][1, 0], y["R"][0, 0]))), 1.0)
        for x, y in zip(a, L.believed_views(a, 3, mount=0.0, pitch=1.0)):
            self.assertAlmostEqual(abs(math.degrees(math.asin(x["R"][2, 0]) - math.asin(y["R"][2, 0]))), 1.0)


class Scoring(unittest.TestCase):
    def one(self, objs, boxes, **k):
        rows, extra = B.score(dict(path=PATH, objects=objs), SEEN, boxes, PATH, **k)
        return rows, extra, B.summary(rows, extra)

    def test_exact(self):
        r, extra, s = self.one([BOX], [dict(BOX, cov=np.eye(2) * 1e-4)])
        self.assertAlmostEqual(r[0]["near_error"], 0.0)
        self.assertEqual((s["near_too_far"], s["near_within_20cm"], s["in_ellipse"], s["no_box"], extra), (0.0, 1.0, 1.0, 0.0, 0))

    def test_a_box_too_far_and_one_too_near(self):
        self.assertEqual(self.one([BOX], [dict(BOX, y=2.15)])[2]["near_too_far"], 1.0)
        self.assertEqual(self.one([BOX], [dict(BOX, y=1.85)])[2]["near_too_far"], 0.0)

    def test_missing_and_extra(self):
        r, extra, s = self.one([BOX], [dict(BOX, x=6.0)])
        self.assertEqual((r[0]["found"], extra, s["no_box"], s["near_too_far"]), (False, 1, 1.0, None))

    def test_pair_as_two_as_one_and_half(self):
        p = [dict(BOX, pair=1), dict(BOX, x=4.0, id=2, pair=1)]
        one = dict(BOX, x=3.5, l=2.0)
        self.assertEqual([self.one(p, b)[2]["pair_ok"] for b in (p, [one], [p[0]])], [1.0, 1.0, 0.0])
        self.assertEqual([self.one(p, b)[2]["pair_two"] for b in (p, [one])], [1.0, 0.0])

    def test_the_pose_noise_belongs_to_the_chair_frame_only(self):
        r, _, _ = self.one([BOX], [dict(BOX, y=2.05, cov=np.eye(2) * 1e-4)], pose_sd=(0.05, 0.0))
        self.assertAlmostEqual(r[0]["nees2_map"], 25.0)
        self.assertAlmostEqual(r[0]["nees2"], 0.0025 / 0.0026)


class Early(unittest.TestCase):
    def test_a_box_reported_early_is_judged_at_the_closest_approach(self):
        now = PATH + [0.0, 0.0, 0.0]
        now[10:] = now[10:] + [0.0, 0.3, 0.0]                               # odometry jumps after the box was reported at frame 5
        r, _ = B.score(dict(path=PATH, objects=[BOX]), SEEN, [dict(BOX)], now, carry=5)
        self.assertAlmostEqual(r[0]["near_error"], 0.0)
        self.assertEqual(r[0]["closest"], 13)

    def test_a_stray_box_is_told_from_none(self):
        for x, stray in ((4.2, True), (5.0, False)):
            r, _ = B.score(dict(path=PATH, objects=[dict(BOX, l=0.2)]), SEEN, [dict(BOX, x=x, l=0.2)], PATH)
            self.assertEqual((r[0]["found"], r[0]["stray"]), (False, stray))

    def test_the_contact_box_is_scored_beside_the_fit(self):
        r, _ = B.score(dict(path=PATH, objects=[BOX]), SEEN, [dict(BOX, contact=dict(BOX, y=1.9))], PATH)
        self.assertAlmostEqual(r[0]["contact_error"], -0.1)


class Ahead(unittest.TestCase):
    def test_the_chair_stops_before_the_object(self):
        for seed in range(1000, 1020):
            sc = S.make_scene_ahead(seed)
            o, (x, y, a) = sc["objects"][0], sc["path"][-1]
            d = S.point_to_polygon(sc["path"][:, :2], S.footprint(o))
            self.assertEqual(d.argmin(), len(d) - 1)
            self.assertTrue(1.0 - 1e-6 <= d[-1] <= 1.5 + 1e-6)
            self.assertLessEqual(abs(-math.sin(a) * (o["x"] - x) + math.cos(a) * (o["y"] - y)), 0.4 + 1e-9)
            self.assertGreater(math.cos(a) * (o["x"] - x) + math.sin(a) * (o["y"] - y), 0.9)
            self.assertEqual([q["ahead"] for q in sc["objects"]], [True] + [False] * (len(sc["objects"]) - 1))

    def test_only_the_object_ahead_is_reported_whatever_its_bearing(self):
        row = dict(found=True, near_error=0.0, contact_error=0.0, centre_error=0.0, frames=30, frames4=20, bearing_deg=2.0, pair=0, closest=40, near_min=0.0, near_reported=0.0, near_sd=0.1, stray=False)
        rows = [dict(row, id=1, ahead=True), dict(row, id=2, ahead=False, near_error=9.0, bearing_deg=90.0)]
        r = L.report(dict(ahead=True, case="noise", scale=1.0, rig="v4", rows=dict(fit=rows), extra=dict(fit=0), stats=dict(s=0.0, object_frames=1, masks=1, swaps=0, wrong=0, unassigned=0, merged=0)))
        self.assertEqual((r["fit"]["eligible"], r["fit"]["near_too_far"], r["fit"]["safe"]["n"]), (1, 0.0, 1))


class MoreMounts(unittest.TestCase):
    def test_common_yaw_turns_all_cameras_the_same_way(self):
        v = S.rig("v4")
        b = L.believed_views(v, 3, yaw_all=1.0)
        turn = [math.degrees(math.atan2(*(p["R"] @ q["R"].T)[[1, 0], [0, 0]])) for p, q in zip(b, v)]
        np.testing.assert_allclose(turn, [turn[0]] * len(v), atol=1e-9)
        self.assertAlmostEqual(abs(turn[0]), 1.0)

    def test_roll_keeps_the_optical_axis_and_the_two_views_of_a_camera_together(self):
        v = S.rig("v4")
        b = L.believed_views(v, 3, roll=1.0)
        for i, (p, q) in enumerate(zip(b, v)):
            np.testing.assert_allclose(p["R"][:, 0], q["R"][:, 0], atol=1e-12)
            np.testing.assert_allclose(p["pos"], q["pos"])
            t = q["R"].T @ p["R"]
            self.assertAlmostEqual(abs(math.degrees(math.atan2(t[2, 1], t[1, 1]))), 1.0)
            if i % 2:
                np.testing.assert_allclose(t, last, atol=1e-12)
            last = t

    def test_the_older_cases_did_not_change(self):
        v = S.rig("v4")
        for p, q in zip(L.believed_views(v, 5, mount=1.0, pitch=1.0), L.believed_views(v, 5, mount=1.0, pitch=1.0, roll=0.0, yaw_all=0.0)):
            np.testing.assert_array_equal(p["R"], q["R"])


class Budgets(unittest.TestCase):
    F = type("F", (), dict(NO_BUDGET=dict(heading=0.0, mount_yaw=0.0, mount_xy=0.0, pitch=0.0, time=0.0, roll=0.0, yaw_all=0.0)))

    def test_all_six_at_half(self):
        b = L.budget_of("half6", {}, self.F)
        self.assertEqual([round(math.degrees(b[k]), 6) for k in ("mount_yaw", "pitch", "roll", "yaw_all")], [0.5] * 4)
        self.assertEqual(L.budget_of("half", {}, self.F)["roll"], 0.0)

    def test_case_and_fixed(self):
        a = L.budget_of("case", dict(mount=1.0, mount_cm=0.0), self.F)
        self.assertEqual((a["mount_xy"], a["heading"], round(math.degrees(a["mount_yaw"]), 6)), (0.0, 0.0, 1.0))
        b = L.budget_of("half", dict(mount=1.0), self.F)
        self.assertAlmostEqual(b["mount_xy"], 0.01)
        self.assertAlmostEqual(math.degrees(b["heading"]) * 5, 0.5)
        self.assertAlmostEqual(b["time"], 0.025)
        self.assertFalse(any(L.budget_of("none", {}, self.F)[k] for k in self.F.NO_BUDGET))


if __name__ == "__main__":
    unittest.main()
