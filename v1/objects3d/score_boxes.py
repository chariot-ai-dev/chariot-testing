"""Scores reported side boxes against a drawn scene. Knows nothing of how the boxes were found: it takes plain dicts
(x, y, yaw, l, w, and optionally cov, 2 x 2 of the centre) in the frame of the poses the method believed.
Definitions: README.md, 'Level 0'. Needs numpy only."""
import math

import numpy as np

import scenes as S


def _to(pose_from, pose_to, box):
    """the same box as seen from the chair, carried from one pose to another"""
    d = pose_to[2] - pose_from[2]
    c, s = math.cos(d), math.sin(d)
    x, y = box["x"] - pose_from[0], box["y"] - pose_from[1]
    return dict(box, kind="box", x=pose_to[0] + c * x - s * y, y=pose_to[1] + s * x + c * y, yaw=box["yaw"] + d)


def covers(box, objs, margin=0.10, share=0.8):
    """does one box hold at least `share` of each object's footprint?"""
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    for o in objs:
        g = (np.arange(10) + 0.5) / 10 - 0.5
        a, b = np.meshgrid(g * o["l"], g * o["w"])
        co, so = math.cos(o["yaw"]), math.sin(o["yaw"])
        x, y = o["x"] + co * a - so * b - box["x"], o["y"] + so * a + co * b - box["y"]
        if ((np.abs(c * x + s * y) <= box["l"] / 2 + margin) & (np.abs(-s * x + c * y) <= box["w"] / 2 + margin)).mean() < share:
            return False
    return True


def score(scene, seen, boxes, believed, pose_sd=(0.0, 0.0), carry=None):
    """carry: the frame at which the boxes were reported and through whose pose they are carried (default: each object's closest approach).
    The near surface is always measured from where the chair is at the closest approach. A box may bring 'contact', a second box of the same
    object, and 'cov_at', {frame: covariance of the centre for a chair at that frame}. pose_sd: the noise of one pose the method states (m per axis, rad). A box is judged in the chair's frame, through one pose, so that
    noise is added to the box's covariance; nees2_map leaves it out and compares in the odometry frame. seen: {id: dict(frames, frames4, bearing_deg)}; believed: the poses the method used. -> one row per object, extra boxes"""
    path, objs, rows = scene["path"], scene["objects"], []
    F = [S.footprint(o) for o in objs]
    at = [int(S.point_to_polygon(path[:, :2], f).argmin()) for f in F]
    cand = []
    for j, (o, f, i) in enumerate(zip(objs, F, at)):
        for k, b in enumerate(boxes):
            q = _to(believed[i if carry is None else carry], path[i if carry is None else carry], b)
            gap = S.polygon_gap(S.footprint(q), f)
            if gap <= 0.5:
                cand.append((math.hypot(q["x"] - o["x"], q["y"] - o["y"]), j, k))
    pair = [j for j, o in enumerate(objs) if o["pair"]]
    of, used, as_one = {}, set(), None
    for d, j, k in sorted(cand):
        if j not in of and k not in used:
            of[j] = k
            used.add(k)
    if pair and sum(j in of for j in pair) < 2:                            # one box for both?
        for k in [of[j] for j in pair if j in of]:
            c0 = at[pair[0]] if carry is None else carry
            if covers(_to(believed[c0], path[c0], boxes[k]), [objs[j] for j in pair]):
                as_one = k
    for j, (o, f, i) in enumerate(zip(objs, F, at)):
        r = dict(id=o["id"], ahead=o.get("ahead", False), kind=o["kind"], pair=o["pair"], truth_near=float(S.point_to_polygon(path[i, :2], f)[0]), **seen.get(o["id"], dict(frames=0, frames4=0, bearing_deg=0.0)))
        k = of.get(j)
        if o["pair"]:
            r["pair_two"], r["pair_one"] = all(p in of for p in pair), as_one is not None
            r["pair_first"] = j == pair[0]                                 # the stricter count: one row per pair, each box on its own object
            r["pair_strict"] = r["pair_two"] and all(S.polygon_gap(S.footprint(_to(believed[at[p] if carry is None else carry], path[at[p] if carry is None else carry], boxes[of[p]])), F[p]) == 0.0 for p in pair)
            if as_one is not None:
                k = as_one
                r["truth_near"] = min(float(S.point_to_polygon(path[i, :2], F[p])[0]) for p in pair)
        r["found"], r["closest"], r["box"] = k is not None, i, k
        c0 = i if carry is None else carry
        if k is None:
            away = [math.hypot(q["x"] - o["x"], q["y"] - o["y"]) for q in (_to(believed[c0], path[c0], b) for m, b in enumerate(boxes) if m not in used)]
            r["stray"] = bool(away) and min(away) <= 1.5
        else:
            q = _to(believed[c0], path[c0], boxes[k])
            r["near_error"] = float(S.point_to_polygon(path[i, :2], S.footprint(q))[0]) - r["truth_near"]
            e = np.array([q["x"] - o["x"], q["y"] - o["y"]])
            r["centre_error"] = float(np.hypot(*e))
            if boxes[k].get("contact"):
                r["contact_error"] = float(S.point_to_polygon(path[i, :2], S.footprint(_to(believed[c0], path[c0], boxes[k]["contact"])))[0]) - r["truth_near"]
            if boxes[k].get("cov") is not None and not (o["pair"] and as_one is not None):
                d = path[c0, 2] - believed[c0][2]
                c, s = math.cos(d), math.sin(d)
                H = np.array([[c, -s], [s, c]])
                P = np.asarray(boxes[k].get("cov_at", {}).get(c0, boxes[k]["cov"]))[:2, :2]
                a = np.array([-(q["y"] - path[c0, 1]), q["x"] - path[c0, 0]])
                r["nees2"] = float(e @ np.linalg.solve(H @ P @ H.T + np.eye(2) * pose_sd[0] ** 2 + np.outer(a, a) * pose_sd[1] ** 2, e))
                e = np.array([boxes[k]["x"] - o["x"], boxes[k]["y"] - o["y"]])
                r["nees2_map"] = float(e @ np.linalg.solve(P, e))
                r["map_error"] = float(np.hypot(*e))
        r["with_merged_pair"] = as_one is not None
        if o["pair"] and as_one is not None:                               # one box for both must also reach the nearer one's near edge
            r["pair_strict"] = r["near_error"] <= 0.10
        rows.append(r)
    return rows, len(boxes) - len(used)


def summary(rows, extra, min_bearing=20.0):
    """the bars of level 0; None where nothing was counted"""
    share = lambda x: float(np.mean(x)) if len(x) else None
    el = [r for r in rows if r["bearing_deg"] >= min_bearing and r["frames"] >= 1]
    m = [r for r in el if r["found"]]
    e = np.array([r["near_error"] for r in m])
    pairs = [r for r in el if r["pair"]]
    must = [r for r in rows if r["frames4"] > 5]
    n2 = [r["nees2"] for r in m if "nees2" in r and not r.get("with_merged_pair")]    # as in the first three records: without scenes with a merged pair
    na = [r["nees2"] for r in m if "nees2" in r]
    strict = [r["pair_strict"] for r in pairs if r.get("pair_first")]
    return dict(objects=len(rows), eligible=len(el), matched=len(m), extra_boxes=extra,
                near_too_far=share(e > 0.10), near_within_20cm=share(np.abs(e) <= 0.20), near_median=float(np.median(e)) if len(e) else None,
                centre_median=float(np.median([r["centre_error"] for r in m])) if m else None,
                pair_ok=share([r["pair_two"] or r["pair_one"] for r in pairs]), pair_two=share([r["pair_two"] for r in pairs]),
                in_ellipse=share(np.array(n2) <= 5.991), in_ellipse_map=share(np.array([r["nees2_map"] for r in m if "nees2_map" in r]) <= 5.991), n_ellipse=len(n2), in_ellipse_all=share(np.array(na) <= 5.991), n_ellipse_all=len(na), pair_strict=share(strict), n_pair_strict=len(strict), no_box=share([not r["found"] for r in must]), n_must=len(must))


BARS = dict(near_too_far=(0.0, 0.05), near_within_20cm=(0.90, 1.0), pair_ok=(0.95, 1.0), in_ellipse=(0.90, 0.98), no_box=(0.0, 0.05))


def passes(s):
    return {k: s[k] is not None and lo <= s[k] <= hi for k, (lo, hi) in BARS.items()}
