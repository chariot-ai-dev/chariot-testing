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


def believed_views(views, seed, mount=0.0, pitch=0.0, **_):
    """mount: each of the four cameras is off by that many degrees of yaw and twice as many cm; pitch: all by the same angle"""
    rng, out = np.random.default_rng([seed, 8]), []
    sign = rng.choice([-1, 1])
    for i in range(0, len(views), 2):                                      # the two views of one camera move together
        a, b = rng.choice([-1, 1]) * math.radians(mount), rng.uniform(0, 2 * math.pi)
        for v in views[i:i + 2]:
            c, s = math.cos(a), math.sin(a)
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ v["R"]
            yaw, pit = math.atan2(R[1, 0], R[0, 0]), math.asin(np.clip(R[2, 0], -1, 1))
            out.append(dict(v, R=S.rot(yaw, pit + sign * math.radians(pitch)), pos=v["pos"] + 0.02 * mount * np.array([math.cos(b), math.sin(b), 0])))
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


def draw(a, F):
    views = S.rig(a.rig)
    for seed in seeds(a.seeds):
        sc = S.make_scene(seed)
        rng, path = np.random.default_rng([seed, 1]), sc["path"]
        pair, hull, poses = [o["id"] for o in sc["objects"] if o["pair"]], Hull(path), believed_poses(path, seed)
        out, px = dict(plain=[], merge30=[], merge100=[]), {o["id"]: np.zeros(len(path)) for o in sc["objects"]}
        for i, pose in enumerate(path):
            m30 = rng.random() < 0.3
            row = {k: [] for k in out}
            for v in views:
                lab = S.draw(v, pose, sc["objects"], rng, 1.0)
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
        with open(os.path.join(a.cache, f"{a.rig}_{seed}.pkl"), "wb") as fh:
            pickle.dump(dict(scene=sc, seen=seen, masks=out, hull=hull.boxes()), fh)


def run(a, F):
    case = {k: (v * a.scale if isinstance(v, float) else v) for k, v in CASES[a.case].items()}
    views, rows, extra, stats = S.rig(a.rig), dict(fit=[], contact=[], hull=[]), dict(fit=0, contact=0, hull=0), dict(swaps=0, masks=0, wrong=0, unassigned=0, merged=0, s=0.0, object_frames=0, tracks=0)
    for seed in seeds(a.seeds):
        with open(os.path.join(a.cache, f"{a.rig}_{seed}.pkl"), "rb") as fh:
            d = pickle.load(fh)
        path, rng = d["scene"]["path"], np.random.default_rng([seed, 9])
        poses, V = believed_poses(path, seed, **case), believed_views(views, seed, **case)
        now = believed_poses(path, seed, **dict(case, dt=0.0))                # who uses the box has the pose of now, not the late one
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
        stats["merged"] += T.merged
        t = time.perf_counter()
        boxes = T.finish()
        stats["s"] += time.perf_counter() - t
        for w in who.values():
            stats["swaps"] += sum(x != y for x, y in zip(w, w[1:]))
            stats["wrong"] += len(w) - max(w.count(x) for x in set(w))
        stats["tracks"] += len(boxes)
        con = [F.contact_box([x for k in b["tracks"] for x in T.tracks[k]["obs"]]) for b in boxes]
        for name, bx in (("fit", [dict(b, cov=b["cov"][:2, :2].tolist()) for b in boxes]), ("contact", [b for b in con if b]), ("hull", d["hull"] if a.case == "noise" else None)):
            if bx is None:
                continue
            r, e = B.score(d["scene"], d["seen"], bx, now, (F.DEFAULT["pose_xy"], F.DEFAULT["pose_yaw"]))
            rows[name] += [dict(x, seed=seed) for x in r]
            extra[name] += e
    return dict(case=a.case, scale=a.scale, rig=a.rig, rows=rows, extra=extra, stats=stats)


def seeds(s):
    lo, hi = (int(x) for x in s.split(":"))
    return range(lo, hi)


def report(r):
    out = dict(case=r["case"], scale=r["scale"], rig=r["rig"], ms_per_object_frame=round(1e3 * r["stats"]["s"] / max(r["stats"]["object_frames"], 1), 2), **{k: r["stats"][k] for k in ("masks", "swaps", "wrong", "unassigned", "merged")})
    for k, v in r["rows"].items():
        if v:
            s = B.summary(v, r["extra"][k])
            out[k] = dict({x: round(y, 3) if isinstance(y, float) else y for x, y in s.items()}, passes=B.passes(s))
    return out


def joined(files):
    """parts of the same case, scale and rig (other seeds) -> one result each"""
    out = {}
    for f in files:
        with open(f) as fh:
            d = json.load(fh)
        r = out.setdefault((d["rig"], d["case"], d["scale"]), d)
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
