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

import scenes as S
import score_boxes as B

CASES = {
    "clean": dict(noise=0), "noise": {}, "heading05": dict(heading=0.5), "heading1": dict(heading=1.0), "mount": dict(mount=1.0),
    "pitch": dict(pitch=1.0), "time50": dict(dt=0.05), "all": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05), "missing": dict(drop=0.2),
    "roll": dict(roll=1.0), "yaw_all": dict(yaw_all=1.0), "all6": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05, roll=1.0, yaw_all=1.0),
    "mount_yaw": dict(mount=1.0, mount_cm=0.0), "mount_xy": dict(mount=0.0, mount_cm=2.0),
    "merge30": dict(masks="merge30"), "merge100": dict(masks="merge100"),
    "everything": dict(heading=1.0, mount=1.0, pitch=1.0, dt=0.05, drop=0.2, masks="merge30")}


def believed_poses(path, seed, noise=1, heading=0.0, dt=0.0, **_):
    """what the odometry says: the start is exact, heading drifts by `heading` degrees over 5 m, images are dt seconds older than their pose"""
    rng = np.random.default_rng([seed, 7])
    p, sign = path.copy(), rng.choice([-1, 1])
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


def believed_views(views, seed, mount=0.0, pitch=0.0, mount_cm=None, roll=0.0, yaw_all=0.0, **_):
    """mount: each of the four cameras is off by that many degrees of yaw and twice as many cm (or mount_cm); pitch, yaw_all: all by the same angle;
    roll: each camera by that angle about its optical axis"""
    rng, out = np.random.default_rng([seed, 8]), []
    sign, cm = rng.choice([-1, 1]), 2.0 * mount if mount_cm is None else mount_cm
    more = np.random.default_rng([seed, 10])                               # its own numbers, so that the older cases stay what they were
    turn = more.choice([-1, 1]) * math.radians(yaw_all)
    for i in range(0, len(views), 2):                                      # the two views of one camera move together
        a, b = rng.choice([-1, 1]) * math.radians(mount) + turn, rng.uniform(0, 2 * math.pi)
        g = more.choice([-1, 1]) * math.radians(roll)
        Q = np.array([[1.0, 0, 0], [0, math.cos(g), -math.sin(g)], [0, math.sin(g), math.cos(g)]])
        for v in views[i:i + 2]:
            c, s = math.cos(a), math.sin(a)
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ v["R"]
            yaw, pit = math.atan2(R[1, 0], R[0, 0]), math.asin(np.clip(R[2, 0], -1, 1))
            out.append(dict(v, R=S.rot(yaw, pit + sign * math.radians(pitch)) @ Q, pos=v["pos"] + 0.01 * cm * np.array([math.cos(b), math.sin(b), 0])))
    return out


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


def run(a, F):
    case = {k: (v * a.scale if isinstance(v, float) else v) for k, v in CASES[a.case].items()}
    budget = {n: budget_of(n, case, F) for n in a.budget.split(",")}
    views, rows, extra, stats = S.rig(a.rig), {k: [] for k in ("fit", "contact", "hull", "early1", "early2")}, dict(fit=0, contact=0, hull=0, early1=0, early2=0), dict(swaps=0, masks=0, wrong=0, unassigned=0, merged=0, s=0.0, object_frames=0, tracks=0)
    for seed in seeds(a.seeds):
        with open(cached(a, seed), "rb") as fh:
            d = pickle.load(fh)
        path, rng = d["scene"]["path"], np.random.default_rng([seed, 9])
        poses, V = believed_poses(path, seed, **case), believed_views(views, seed, **case)
        now = believed_poses(path, seed, **dict(case, dt=0.0))                # who uses the box has the pose of now, not the late one
        near = {o["id"]: int(S.point_to_polygon(path[:, :2], S.footprint(o)).argmin()) for o in d["scene"]["objects"]}
        T, who = F.Tracker(V), {}
        for i, ms in enumerate(d["masks"][case.get("masks", "plain")]):
            ms = [[m for m in q if rng.random() >= case.get("drop", 0.0)] for q in ms]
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
    return dict(ahead=a.ahead, case=a.case, scale=a.scale, rig=a.rig, budget=a.budget, k=a.k, rows=rows, extra=extra, stats=stats)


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


def report(r):
    ahead = r.get("ahead", False)                                          # there only the object ahead is judged, whatever its bearing did
    least = 0.0 if ahead else 20.0
    out = dict(ahead=ahead, case=r["case"], scale=r["scale"], rig=r["rig"], budget=r.get("budget", "none"), k=r.get("k", 0), ms_per_object_frame=round(1e3 * r["stats"]["s"] / max(r["stats"]["object_frames"], 1), 2), **{k: r["stats"][k] for k in ("masks", "swaps", "wrong", "unassigned", "merged")})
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
        r = out.setdefault((d.get("ahead", False), d["rig"], d["case"], d["scale"], d.get("budget", "none"), d.get("k", 0)), d)
        if r is not d:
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
