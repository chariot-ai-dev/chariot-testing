"""Level 0 of the side objects: drawn scenes, exact truth, chosen errors.

  level0.py draw --fit DIR --rig v4 --seeds 0:100 --cache DIR     masks -> outlines, and the hull baseline
  level0.py run  --fit DIR --rig v4 --seeds 0:100 --cache DIR --case noise [--scale 1] [--out FILE]
  level0.py report FILE...                                         one line per case, parts of a case joined
--fit: the directory of side_objects.py (chariot-spatial/objects3d). Cases: README.md, 'Level 0'."""
import argparse
import json
import math
import os
import pickle
import sys
import time

import numpy as np

import clearance as C
import scenes as S
import score_boxes as B

CASES = {
    "clean": dict(noise=0), "noise": {}, "heading05": dict(heading=0.5), "heading1": dict(heading=1.0), "mount": dict(mount=1.0),
    "pitch": dict(pitch=1.0), "time50": dict(dt=0.05), "all": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05), "missing": dict(drop=0.2),
    "roll": dict(roll=1.0), "yaw_all": dict(yaw_all=1.0), "all6": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05, roll=1.0, yaw_all=1.0),
    "mount_yaw": dict(mount=1.0, mount_cm=0.0), "mount_xy": dict(mount=0.0, mount_cm=2.0),
    "merge30": dict(masks="merge30"), "merge100": dict(masks="merge100"),
    "everything": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05, drop=0.2, masks="merge30")}


def believed_poses(path, seed, noise=1, heading=0.0, dt=0.0, turn=0, **_):
    """what the odometry says: the start is exact, heading drifts by `heading` degrees over 5 m, images are dt seconds older than their pose;
    turn: the sign of the drift, + = left, 0 = at random"""
    rng = np.random.default_rng([seed, 7])
    p, sign = path.copy(), rng.choice([-1, 1])
    sign = turn or sign
    if dt:                                                                 # the pose used is the chair's, dt after the image
        d = np.gradient(p, axis=0) * S.FPS
        p = p + d * dt
    if heading:
        step = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)
        e = np.concatenate([[0], np.cumsum(step)]) * math.radians(heading) / 5.0 * sign
        out = p.copy()
        for i in range(1, len(p)):
            dx, dy = p[i, :2] - p[i - 1, :2]
            c, s = math.cos((e[i] + e[i - 1]) / 2), math.sin((e[i] + e[i - 1]) / 2)
            out[i, :2] = out[i - 1, :2] + [c * dx - s * dy, s * dx + c * dy]
        out[:, 2] = p[:, 2] + e
        p = out
    n = rng.normal(0, 1, p.shape) * [0.02 / math.sqrt(2), 0.02 / math.sqrt(2), math.radians(0.5)]
    return p + n * noise


def believed_views(views, seed, mount=0.0, pitch=0.0, mount_cm=None, roll=0.0, yaw_all=0.0, sign=0, yaw_sign=0, **_):
    """mount: each of the four cameras is off by that many degrees of yaw and twice as many cm (or mount_cm); pitch, yaw_all: all by the same angle;
    roll: each camera by that angle about its optical axis. sign: of the pitch error, yaw_sign: of the common yaw, + = left; 0 = at random"""
    rng, out = np.random.default_rng([seed, 8]), []
    drawn, cm = rng.choice([-1, 1]), 2.0 * mount if mount_cm is None else mount_cm
    sign = sign or drawn
    more = np.random.default_rng([seed, 10])                               # its own numbers, so that the older cases stay what they were
    drawn = more.choice([-1, 1])
    yaw = (yaw_sign or drawn) * math.radians(yaw_all)
    for i in range(0, len(views), 2):                                      # the two views of one camera move together
        a, b = rng.choice([-1, 1]) * math.radians(mount) + yaw, rng.uniform(0, 2 * math.pi)
        g = more.choice([-1, 1]) * math.radians(roll)
        Q = np.array([[1.0, 0, 0], [0, math.cos(g), -math.sin(g)], [0, math.sin(g), math.cos(g)]])
        for v in views[i:i + 2]:
            c, s = math.cos(a), math.sin(a)
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ v["R"]
            head, pit = math.atan2(R[1, 0], R[0, 0]), math.asin(np.clip(R[2, 0], -1, 1))
            out.append(dict(v, R=S.rot(head, pit + sign * math.radians(pitch)) @ Q, pos=v["pos"] + 0.01 * cm * np.array([math.cos(b), math.sin(b), 0])))
    return out


def shifted(m, up, F):
    """a mask as it looks when the label image is moved up by that many pixels; an edge cut by the image border stays cut"""
    return dict(m, h=m["h"] - up * F.N[:, 1], foot=m["foot"] - [0.0, up]) if up else m


def side_of(path, o):
    """+1: the object stands left of the path, -1: right"""
    x, y, a = path[S.point_to_polygon(path[:, :2], S.footprint(o)).argmin()]
    return 1 if math.cos(a) * (o["y"] - y) - math.sin(a) * (o["x"] - x) > 0 else -1


class Hull:
    """Baseline: all masks pooled in 0.2 m voxels; full where at least 3 views and 80 % of the views show a mask. Aligned pixels."""

    def __init__(self, path, v=0.2):
        self.v, self.lo = v, path[:, :2].min(0) - 7.0
        n = np.ceil((path[:, :2].max(0) + 7.0 - self.lo) / v).astype(int)
        self.shape = (n[0], n[1], 13)
        g = np.stack(np.meshgrid(*[np.arange(k) + 0.5 for k in self.shape], indexing="ij"), -1).reshape(-1, 3) * v
        self.p = g + [self.lo[0], self.lo[1], 0]
        self.hit, self.all = np.zeros(len(g), np.uint16), np.zeros(len(g), np.uint16)

    def add(self, lab, view, pose):
        pos, R = S.camera_in_world(view, pose)
        k = np.nonzero((np.abs(self.p[:, :2] - pos[:2]) < 8).all(1))[0]
        e = (self.p[k] - pos) @ R
        m = e[:, 0] > 0.1
        k, e = k[m], e[m]
        u = np.floor(view["w"] / 2 - view["f"] * e[:, 1] / e[:, 0]).astype(int)
        w = np.floor(view["h"] / 2 - view["f"] * e[:, 2] / e[:, 0]).astype(int)
        m = (u >= 0) & (u < view["w"]) & (w >= 0) & (w < view["h"]) & ((e * e).sum(1) < 64)
        self.all[k[m]] += 1
        self.hit[k[m]] += lab[w[m], u[m]] > 0

    def boxes(self):
        import cv2
        from scipy import ndimage
        lab, n = ndimage.label(((self.hit >= 3) & (self.hit >= 0.8 * self.all)).reshape(self.shape), np.ones((3, 3, 3)))
        out = []
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            x, y, _ = np.nonzero(lab[sl] == i)
            if len(x) < 4:
                continue
            c = np.unique(np.stack([x + sl[0].start, y + sl[1].start], 1), axis=0)
            (cx, cy), (a, b), ang = cv2.minAreaRect(((c + 0.5) * self.v).astype(np.float32))
            out.append(dict(x=cx + self.lo[0], y=cy + self.lo[1], yaw=math.radians(ang), l=a + self.v, w=b + self.v))
        return out


def cached(a, seed):
    return os.path.join(a.cache, f"{a.rig}_{'ahead_' if a.ahead else ''}{seed}.pkl")


def draw(a, F):
    views = S.rig(a.rig)
    for seed in seeds(a.seeds):
        sc = S.make_scene_ahead(seed) if a.ahead else S.make_scene(seed)
        rng, path = np.random.default_rng([seed, 1]), sc["path"]
        pair, hull, poses = [o["id"] for o in sc["objects"] if o["pair"]], Hull(path), believed_poses(path, seed)
        out, px = dict(plain=[], merge30=[], merge100=[]), {o["id"]: np.zeros(len(path)) for o in sc["objects"]}
        for i, pose in enumerate(path):
            m30 = rng.random() < 0.3
            row = {k: [] for k in out}
            for v in views:
                lab = S.draw(v, pose, sc["objects"], rng, 1.0)
                if not a.ahead:
                    hull.add(lab, v, poses[i])
                for j in px:
                    px[j][i] += (lab == j).sum()
                for k in out:
                    q, names = S.anonymous(lab, rng, pair if len(pair) == 2 and (k == "merge100" or k == "merge30" and m30) else ())
                    row[k].append([dict(z, true=names[z["id"]]) for z in F.outlines(q, v)])
            for k in out:
                out[k].append(row[k])
        seen = {}
        for o in sc["objects"]:
            f = np.nonzero(px[o["id"]] >= 30)[0]
            b = np.unwrap(np.arctan2(o["y"] - path[f, 1], o["x"] - path[f, 0]) - 0) if len(f) else np.zeros(1)
            d = S.point_to_polygon(path[:, :2], S.footprint(o))
            seen[o["id"]] = dict(frames=len(f), frames4=int((d[f] < 4).sum()), bearing_deg=float(np.degrees(np.ptp(b))))
        with open(cached(a, seed), "wb") as fh:
            pickle.dump(dict(scene=sc, seen=seen, masks=out, hull=hull.boxes()), fh)


BUDGETS = {"full": ("all", 1.0), "half": ("all", 0.5), "quarter": ("all", 0.25), "half6": ("all6", 0.5)}


def budget_of(name, case, F):
    """the error budget given to the fit: 'none'; 'case', the case's own errors at their size and nothing else; or 'full', 'half', 'quarter':
    all errors of the case 'all' at that size, whatever errors there are (the chair does not know which it has); 'half6': the same of the case 'all6'"""
    if name == "none":
        return dict(F.NO_BUDGET, fps=S.FPS)
    if name in BUDGETS:
        case = {k: v * BUDGETS[name][1] for k, v in CASES[BUDGETS[name][0]].items()}
    cm = case.get("mount_cm", 2.0 * case.get("mount", 0.0))
    return dict(heading=math.radians(case.get("heading", 0.0)) / 5.0, mount_yaw=math.radians(case.get("mount", 0.0)), mount_xy=0.01 * cm,
                pitch=math.radians(case.get("pitch", 0.0)), time=case.get("dt", 0.0),
                roll=math.radians(case.get("roll", 0.0)), yaw_all=math.radians(case.get("yaw_all", 0.0)), fps=S.FPS)


def judged(d, boxes, now, T, F, budgets, k, carry=None):
    """judged_one for each budget: the rows of the first, with what the others change under 'alt'"""
    names = list(budgets)
    rows, extra = judged_one(d, boxes, now, T, F, budgets[names[0]], k, carry)
    for n in names[1:]:
        for r, q in zip(rows, judged_one(d, boxes, now, T, F, budgets[n], k, carry)[0]):
            r.setdefault("alt", {})[n] = {x: q[x] for x in ("near_reported", "near_sd", "nees2", "nees2_map") if x in q}
    return rows, extra


def judged_one(d, boxes, now, T, F, budget, k, carry=None):
    """scores a set of reported boxes, with the covariance and the safe distance the method states for the chair at that moment"""
    path = d["scene"]["path"]
    frames = {int(S.point_to_polygon(path[:, :2], S.footprint(o)).argmin()) for o in d["scene"]["objects"]} if carry is None else {carry}
    out = []
    for b in boxes:
        at = {}
        if any(budget[x] for x in F.NO_BUDGET):
            for f in frames:
                if f < len(T.poses):
                    G = F.constant_errors(b, T.poses, f, budget)
                    at[f] = (b["cov"] + G @ G.T)[:2, :2]
        out.append({x: b[x] for x in ("x", "y", "yaw", "l", "w", "contact", "poor")} | dict(cov=b["cov"][:2, :2], cov_at=at))
    rows, extra = B.score(d["scene"], d["seen"], out, now, (F.DEFAULT["pose_xy"], F.DEFAULT["pose_yaw"]), carry)
    for r in rows:
        if r["found"]:
            c = r["closest"] if carry is None else carry
            t, m = path[c], now[c]                                         # where the chair will be closest, in the map it believes in
            dx, dy, a = *(path[r["closest"], :2] - t[:2]), m[2] - t[2]
            p = m[:2] + [math.cos(a) * dx - math.sin(a) * dy, math.sin(a) * dx + math.cos(a) * dy]
            q = F.near_surface(boxes[r["box"]], boxes[r["box"]]["contact"], p, T.poses, min(c, len(T.poses) - 1), budget, k)
            r.update(near_reported=q["near"] - r["truth_near"], near_min=min(q[x] for x in ("fit_not_for_clearance", "contact") if q[x] is not None) - r["truth_near"],
                     near_sd=q["fit_sd"], poor=bool(boxes[r["box"]]["poor"]))
    return rows, extra


def cleared(d, boxes, now, T, F, budgets, q, rect, visible):
    """the chair at frame q: how far can it drive on, by the truth and by the reported boxes; and each object in its way. README.md, 'Clearance'"""
    path, objs = d["scene"]["path"], d["scene"]["objects"]
    bend = (path[-1, 2] - path[0, 2]) / ((len(path) - 1) * S.SPEED / S.FPS)   # the curvature the chair is told to drive
    true, own = C.onward(path[q], bend), C.onward(now[q], bend)
    shapes = [S.footprint(o) for o in objs]
    out = dict(seed=d["scene"]["seed"], frame=q, free=C.free(true, rect, shapes), boxes=len(boxes))
    rows, _ = B.score(d["scene"], d["seen"], [{k: b[k] for k in ("x", "y", "yaw", "l", "w")} for b in boxes], now, carry=q)
    out["fit"] = C.free(own, rect, [S.footprint(dict(b, kind="box")) for b in boxes])
    out["objects"] = [dict(id=o["id"], kind=o["kind"], side=side_of(path, o), pair=o["pair"], ahead=o.get("ahead", False), at=C.first(true, rect, f), visible=int(visible[o["id"]]), found=r["found"],
                           truth=float(S.point_to_polygon(path[q, :2], f)[0])) for o, f, r in zip(objs, shapes, rows)]
    c, s = math.cos(now[q][2] - path[q][2]), math.sin(now[q][2] - path[q][2])
    rest = now[q][:2] + (path[q:, :2] - path[q, :2]) @ np.array([[c, s], [-s, c]])   # the true way still to go, in the map the chair believes in
    for n, budget in budgets.items():
        mine, along, near = [], [], []
        for b in boxes:
            f = S.footprint(dict(b, kind="box"))
            near.append(F.near_surface(b, b["contact"], now[q][:2], T.poses, q, budget)["near"])
            mine.append(C.placed(b, now[q][:2], near[-1]))
            p = rest[S.point_to_polygon(rest, f).argmin()]
            along.append(C.placed(b, p, F.near_surface(b, b["contact"], p, T.poses, q, budget)["near"]))
        out[n] = dict(own=C.free(own, rect, mine), true_path=C.free(own, rect, along))
        for x, r in zip(out["objects"], rows):
            if r["found"]:
                x[n] = near[r["box"]] - x["truth"]
    return out


def run(a, F):
    case = {k: (v * a.scale if isinstance(v, float) else v) for k, v in CASES[a.case].items()}
    case["sign"], case["turn"], case["yaw_sign"], rect, clear = a.sign, a.turn, a.yaw_sign, C.rectangle(a.limits) if a.limits else None, []
    budget = {n: budget_of(n, case, F) for n in a.budget.split(",")}
    views, rows, extra, stats = S.rig(a.rig), {k: [] for k in ("fit", "contact", "hull", "early1", "early2")}, dict(fit=0, contact=0, hull=0, early1=0, early2=0), dict(swaps=0, masks=0, wrong=0, unassigned=0, merged=0, s=0.0, object_frames=0, tracks=0)
    for seed in seeds(a.seeds):
        with open(cached(a, seed), "rb") as fh:
            d = pickle.load(fh)
        path, rng = d["scene"]["path"], np.random.default_rng([seed, 9])
        poses, V = believed_poses(path, seed, **case), believed_views(views, seed, **case)
        now = believed_poses(path, seed, **dict(case, dt=0.0))                # who uses the box has the pose of now, not the late one
        near = {o["id"]: int(S.point_to_polygon(path[:, :2], S.footprint(o)).argmin()) for o in d["scene"]["objects"]}
        T, who = F.Tracker(V, dict(contact_range=a.contact) if a.contact else None), {}
        visible, last = {o["id"]: 0 for o in d["scene"]["objects"]}, len(path) - 1
        ask = [] if not rect else [last - 10, last - 5, last] if a.ahead else list(range(10, last + 1, 5))
        for i, ms in enumerate(d["masks"][case.get("masks", "plain")]):
            ms = [[shifted(m, a.shift, F) for m in q if rng.random() >= case.get("drop", 0.0)] for q in ms]
            for j in visible:                                              # frames that showed the object so far, whatever the detector dropped
                visible[j] += sum(m["px"] for q in d["masks"]["plain"][i] for m in q if m["true"] == j) >= 30
            hidden = [[{k: v for k, v in m.items() if k != "true"} for m in q] for q in ms]
            t = time.perf_counter()
            g = T.step(hidden, poses[i])
            stats["s"] += time.perf_counter() - t
            stats["object_frames"] += len({m["true"] for q in ms for m in q})
            for q, gq in zip(ms, g):
                for m, k in zip(q, gq):
                    stats["masks"] += 1
                    stats["unassigned"] += k < 0
                    if k >= 0:
                        who.setdefault(k, []).append(m["true"])
            if i in ask:
                clear.append(cleared(d, T.finish(), now, T, F, budget, i, rect, visible))
            want = {n: [x for x, f in near.items() if f - int(n * S.FPS) == i] for n in (1, 2)} if a.early else {}
            if any(want.values()):                                         # the box as it stands n seconds before the closest approach
                r, _ = judged(d, T.finish(), now, T, F, budget, a.k, carry=i)
                for n, ids in want.items():
                    rows[f"early{n}"] += [dict(x, seed=seed) for x in r if x["id"] in ids]
        stats["merged"] += T.merged
        t = time.perf_counter()
        boxes = T.finish()
        stats["s"] += time.perf_counter() - t
        for w in who.values():
            stats["swaps"] += sum(x != y for x, y in zip(w, w[1:]))
            stats["wrong"] += len(w) - max(w.count(x) for x in set(w))
        stats["tracks"] += len(boxes)
        r, e = judged(d, boxes, now, T, F, budget, a.k)
        rows["fit"] += [dict(x, seed=seed) for x in r]
        extra["fit"] += e
        for name, bx in (("contact", [b["contact"] for b in boxes if b["contact"]]), ("hull", d["hull"] if a.case == "noise" else None)):
            if bx is not None:
                r, e = B.score(d["scene"], d["seen"], bx, now)
                rows[name] += [dict(x, seed=seed) for x in r]
                extra[name] += e
    return dict(clear=clear, turn=a.turn, yaw_sign=a.yaw_sign, shift=a.shift, sign=a.sign, contact=a.contact, ahead=a.ahead, case=a.case, scale=a.scale, rig=a.rig, budget=a.budget, k=a.k, rows=rows, extra=extra, stats=stats)


def seeds(s):
    lo, hi = (int(x) for x in s.split(":"))
    return range(lo, hi)


def early_frames(r, back):
    """how many frames the pass had shown when an early box was asked for"""
    return r["closest"] - int(back * S.FPS) + 1


def safe(rows, min_bearing=20.0, alt=None):
    """the reported distance in its three forms: the fit, the nearer of fit and contact, and with the margin"""
    m = [dict(r, **r["alt"][alt]) if alt else r for r in rows if r["bearing_deg"] >= min_bearing and r["found"]]
    if not m:
        return dict(n=0)
    n2, nm = ([r[x] for r in m if x in r] for x in ("nees2", "nees2_map"))
    out = dict(n=len(m), in_ellipse_map=round(float(np.mean(np.array(nm) <= 5.991)), 3) if nm else None, in_ellipse=round(float(np.mean(np.array(n2) <= 5.991)), 3) if n2 else None, eligible=sum(r["bearing_deg"] >= min_bearing for r in rows))
    for k in ("near_error", "contact_error", "near_min", "near_reported"):
        e = np.array([r[k] for r in m if k in r])
        out[k] = dict(too_far=round(float((e > 0.10).mean()), 3), within_20cm=round(float((np.abs(e) <= 0.20).mean()), 3), median=round(float(np.median(e)), 3))
    out.update(beyond_2sd=round(float(np.mean([r["near_error"] > 2 * r["near_sd"] for r in m])), 3))
    return out


def way(q, names, last=40):
    """the clearance measures of one case, per moment asked (frames before the stop; -1 = all together, scenes beside the path)"""
    out = {}
    for w in sorted({last - x["frame"] for x in q}) if names else []:
        g = [x for x in q if last - x["frame"] == w]
        out[f"{w / S.FPS:.0f}s"] = way_of(g, names)
    return out


def upper95(k, n):
    """one-sided 95 % upper bound of a share, exact (Clopper-Pearson): the share at which k or fewer of n would be seen in 5 % of all runs"""
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(40):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)) for i in range(k + 1)) > 0.05 else (lo, p)
    return round(hi, 4)


def way_of(g, names):
    out = dict(n=len(g), blocked_in_truth=int(sum(x["free"] < C.MOST for x in g)))
    forms = dict(fit=lambda x: x["fit"], **{f"{n}:{k}": (lambda x, n=n, k=k: x[n][k]) for n in names for k in ("own", "true_path")})
    for name, f in forms.items():
        e = np.array([f(x) - x["free"] for x in g])
        out[name] = dict(false_clear=int((e > 0.10 + 1e-9).sum()), over_30cm=int((e > 0.30 + 1e-9).sum()), most=round(float(e.max()), 2), false_blocked=int((e < -0.20 - 1e-9).sum()), least=round(float(e.min()), 2), median=round(float(np.median(e)), 3),
                         p10=round(float(np.percentile(e, 10)), 2), false_clear_upper95=upper95(int((e > 0.10 + 1e-9).sum()), len(e)))
    for where, inside in (("in_the_way", True), ("beside", False)):
        o = [y for x in g for y in x["objects"] if (y["at"] < C.MOST) == inside]
        old = [y for y in o if y["visible"] > 5]
        out[where] = dict(n=len(old), young=len(o) - len(old), missing=int(sum(not y["found"] for y in old)), **{n: int(sum(bool(y["found"] and y[n] > 0.10) for y in old)) for n in names})
        if old:
            out[where]["upper95"] = {n: upper95(sum(not y["found"] or y[n] > 0.10 for y in old), len(old)) for n in names}
    return out


def by_side(q, turn, names, last=40):
    """false clear, missing and too far, split by the side of the path: 'towards' = the heading drift (without one, the common yaw) turns towards the object's side"""
    out = {}
    if turn:
        for sgn, label in ((1, "towards"), (-1, "away")):
            t = {}
            for x in q:
                w = t.setdefault(f"{(last - x['frame']) / S.FPS:.0f}s" if x["objects"][0]["ahead"] else "all", dict(scenes=0, **{f"false_clear:{n}": 0 for n in names}, **{f"{k}:{n}": 0 for k in ("in_the_way", "beside") for n in ("n", "missing", *names)}))
                first = min(x["objects"], key=lambda y: y["at"])
                if first["at"] < C.MOST and first["side"] * turn == sgn:
                    w["scenes"] += 1
                    for n in names:
                        w[f"false_clear:{n}"] += x[n]["own"] - x["free"] > 0.10 + 1e-9
                for y in x["objects"]:
                    if y["visible"] > 5 and y["side"] * turn == sgn:
                        k = "in_the_way" if y["at"] < C.MOST else "beside"
                        w[f"{k}:n"] += 1
                        w[f"{k}:missing"] += not y["found"]
                        for n in names:
                            w[f"{k}:{n}"] += bool(y["found"] and y[n] > 0.10)
            out[label] = {k: {a: int(b) for a, b in w.items()} for k, w in t.items()}
    return out


def report(r):
    if r.get("clear"):
        names = r["budget"].split(",")
        extra = dict(way=way(r["clear"], names) if r["ahead"] else dict(all=way_of(r["clear"], names)), by_side=by_side(r["clear"], r.get("turn", 0) or r.get("yaw_sign", 0), names))
    else:
        extra = {}
    ahead = r.get("ahead", False)                                          # there only the object ahead is judged, whatever its bearing did
    least = 0.0 if ahead else 20.0
    out = dict(extra, turn=r.get("turn", 0), yaw_sign=r.get("yaw_sign", 0), shift=r.get("shift", 0.0), sign=r.get("sign", 0), contact_range=r.get("contact", 0), ahead=ahead, case=r["case"], scale=r["scale"], rig=r["rig"], budget=r.get("budget", "none"), k=r.get("k", 0), ms_per_object_frame=round(1e3 * r["stats"]["s"] / max(r["stats"]["object_frames"], 1), 2), **{k: r["stats"][k] for k in ("masks", "swaps", "wrong", "unassigned", "merged")})
    for k, v in r["rows"].items():
        if ahead:
            v = [x for x in v if x["ahead"] and x["frames"] > 5]
        if v:
            s = B.summary(v, r["extra"][k], least)
            out[k] = dict({x: round(y, 3) if isinstance(y, float) else y for x, y in s.items()}, passes=B.passes(s))
            lost = [x for x in v if not x["found"]]
            out[k].update(without_box=len(lost), stray_within_150cm=sum(x["stray"] for x in lost))
            if k in ("fit", "early1", "early2"):
                out[k]["safe"] = safe(v, least)
                for n in v[0].get("alt", {}) or next((x["alt"] for x in v if "alt" in x), {}):
                    out[k]["safe:" + n] = safe(v, least, alt=n)
                if k != "fit":                                             # the pass had just begun: no method could have a box yet
                    out[k]["pass_too_young"] = sum(early_frames(x, int(k[-1])) < 5 for x in lost)
    return out


def joined(files):
    """parts of the same case, scale and rig (other seeds) -> one result each"""
    out = {}
    for f in files:
        with open(f) as fh:
            d = json.load(fh)
        r = out.setdefault((d.get("ahead", False), d.get("turn", 0), d.get("yaw_sign", 0), d.get("shift", 0.0), d.get("sign", 0), d.get("contact") or 0, d["rig"], d["case"], d["scale"], d.get("budget", "none"), d.get("k", 0)), d)
        if r is not d:
            r["clear"] = r.get("clear", []) + d.get("clear", [])
            for k in r["rows"]:
                r["rows"][k] += d["rows"][k]
                r["extra"][k] += d["extra"][k]
            for k in r["stats"]:
                r["stats"][k] += d["stats"][k]
    return [out[k] for k in sorted(out)]


if __name__ == "__main__":
    if sys.argv[1:2] == ["report"]:
        for r in joined(sys.argv[2:]):
            seen = [(x["seed"], x["id"]) for x in r["rows"]["fit"]]
            assert len(seen) == len(set(seen)), "a seed is counted twice"
            print(json.dumps(report(r)))
        sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["draw", "run"])
    ap.add_argument("--fit", required=True); ap.add_argument("--rig", default="v4"); ap.add_argument("--seeds", required=True); ap.add_argument("--cache", required=True)
    ap.add_argument("--case", default="noise", choices=list(CASES)); ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--out", default="")
    ap.add_argument("--budget", default="none"); ap.add_argument("--k", type=float, default=1.0); ap.add_argument("--early", action="store_true"); ap.add_argument("--ahead", action="store_true")
    ap.add_argument("--sign", type=int, default=0, choices=[-1, 0, 1]); ap.add_argument("--contact", type=float, default=0.0); ap.add_argument("--limits", default=""); ap.add_argument("--shift", type=float, default=0.0); ap.add_argument("--turn", type=int, default=0, choices=[-1, 0, 1]); ap.add_argument("--yaw_sign", type=int, default=0, choices=[-1, 0, 1])
    a = ap.parse_args()
    sys.path.insert(0, a.fit)
    import side_objects as F
    if a.what == "draw":
        draw(a, F)
    else:
        r = run(a, F)
        if a.out:
            with open(a.out, "w") as fh:
                json.dump(r, fh)
        print(json.dumps(report(r)))
