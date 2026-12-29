"""Ground truth for evaluating static 3D objects against CARLA recordings.

Frame: right-handed world, x, y in metres, z up, yaw counter-clockwise in radians. CARLA is left-handed:
convert with from_carla(). A path is an N x 4 array (x, y, ground z, yaw), one row per recorded frame.

What it fixes in the prototype's evaluation (runs/2026-12-29-percept-336879b-side-hull-baseline.md):
- the ground height is local (the nearest path row), not one median for the drive;
- the target is the part of an object that the cameras could see, not the centre of its whole box (a lamp's box
  is centred between the post and its arm);
- several truth boxes of one visible thing count once;
- counts are kept for every step, so an empty class is None and never a recall of 0.
"""
import json
import math
import os

import numpy as np

# truth label -> CARLA 0.9.15 semantic tags that may show it
TAGS = {"poles": {6}, "trafficlight": {7}, "trafficsigns": {8}, "static": {20}, "dynamic": {21},
        "vehicle": {14, 15, 16, 18, 19}, "car": {14}, "truck": {15}, "bus": {16}}


def from_carla(x, y, yaw_deg):
    """CARLA x, y, yaw (left-handed, degrees) -> right-handed x, y, yaw (radians)."""
    return x, -y, -math.radians(yaw_deg)


def load_static(path):
    """The static boxes of a truth file. Half extents are made positive: some CARLA boxes come mirrored."""
    with open(path) as f:
        raw = json.load(f)["static"]
    return [dict(b, hx=abs(b["hx"]), hy=abs(b["hy"]), hz=abs(b["hz"])) for b in raw if b["label"] in TAGS]


def eligible(boxes, path, max_range=8.0, max_height=2.6):
    """Boxes whose centre comes within max_range of the path and that reach into 0..max_height above the LOCAL
    ground. Adds approach (m), z0 and z1 (above that ground)."""
    out = []
    for b in boxes:
        d = np.hypot(path[:, 0] - b["cx"], path[:, 1] - b["cy"])
        i = int(d.argmin())
        if d[i] > max_range:
            continue
        # recorded parked vehicles carry no reliable z: they stand on the ground
        cz = b["hz"] if b.get("source") == "record_env" else b["cz"] - path[i, 2]
        z0, z1 = max(0.0, cz - b["hz"]), min(max_height, cz + b["hz"])
        if z1 > z0:
            out.append(dict(b, approach=float(d[i]), z0=z0, z1=z1))
    return out


def _inside(b, pts, margin):
    dx, dy = pts[:, 0] - b["cx"], pts[:, 1] - b["cy"]
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    return ((np.abs(c * dx + s * dy) <= b["hx"] + margin) & (np.abs(-s * dx + c * dy) <= b["hy"] + margin)
            & (pts[:, 2] >= b["z0"] - margin) & (pts[:, 2] <= b["z1"] + margin))


def visible_targets(boxes, pts, tags, frames, min_points=10, margin=0.3, merge=0.5, tag_map=TAGS):
    """The visible part of each eligible box -> (targets, counts).

    pts: N x 3 surface points (world x, y, z above the local ground); tags, frames: per point.
    A target: x, y = middle of the 5-95 % span, long, short = the span along the box's own axes, z0, z1, labels,
    n_points, n_frames. Boxes whose visible centres lie within `merge` m are one target with several labels.
    counts: eligible = no_points + few_points + duplicate + visible."""
    targets, n = [], dict(eligible=len(boxes), no_points=0, few_points=0, duplicate=0, visible=0)
    for b in boxes:
        m = _inside(b, pts, margin) & np.isin(tags, list(tag_map[b["label"]]))
        k = int(m.sum())
        if k < min_points:
            n["no_points" if k == 0 else "few_points"] += 1
            continue
        p = pts[m]
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        a, t = c * p[:, 0] + s * p[:, 1], -s * p[:, 0] + c * p[:, 1]
        (a0, a1), (t0, t1) = np.percentile(a, [5, 95]), np.percentile(t, [5, 95])
        am, tm = (a0 + a1) / 2, (t0 + t1) / 2
        x, y = c * am - s * tm, s * am + c * tm
        same = next((u for u in targets if math.hypot(u["x"] - x, u["y"] - y) < merge), None)
        if same is not None:
            same["labels"] = sorted(set(same["labels"]) | {b["label"]})
            n["duplicate"] += 1
            continue
        z0, z1 = np.percentile(p[:, 2], [5, 95])
        targets.append(dict(x=float(x), y=float(y), yaw=b["yaw"], long=float(max(a1 - a0, t1 - t0)),
                            short=float(min(a1 - a0, t1 - t0)), z0=float(z0), z1=float(z1), labels=[b["label"]],
                            approach=b["approach"], n_points=k, n_frames=int(len(np.unique(frames[m]))),
                            box_offset=float(math.hypot(x - b["cx"], y - b["cy"]))))
        n["visible"] += 1
    return targets, n


def match(found, targets, max_dist=1.0):
    """One found position explains at most one target, nearest pair first -> [(found i, target j, distance)]."""
    if not len(found) or not len(targets):
        return []
    f, t = np.asarray(found, float)[:, :2], np.array([[u["x"], u["y"]] for u in targets])
    d = np.hypot(f[:, None, 0] - t[None, :, 0], f[:, None, 1] - t[None, :, 1])
    out = []
    while True:
        i, j = np.unravel_index(int(d.argmin()), d.shape)
        if not d[i, j] <= max_dist:
            return out
        out.append((int(i), int(j), float(d[i, j])))
        d[i], d[:, j] = np.inf, np.inf


def score(found, targets, max_dist=1.0):
    """Recall and precision from the SAME one-to-one pairs. A second box on a target that is already explained is
    unmatched: it lowers precision, like a box on nothing. Unmatched is not proof of a ghost: it may be a duplicate,
    a moving object or a thing the truth does not list."""
    m = match(found, targets, max_dist)
    return dict(pairs=m, recall=rate(len(m), len(targets)), precision=rate(len(m), len(found)))


def rate(hits, n, z=1.96):
    """Hits, count, ratio and its 95 % Wilson interval. With n = 0 the ratio is None, not 0."""
    if n == 0:
        return dict(hits=0, n=0, ratio=None, low=None, high=None)
    p, d = hits / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return dict(hits=hits, n=n, ratio=p, low=max(0.0, c - h), high=min(1.0, c + h))


def recordings(purpose, path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "split.json")):
    """The recordings allowed for 'tune' or 'held_out'. Every recording of a town is on the same side."""
    with open(path) as f:
        split = json.load(f)
    towns = {k: set(split[k]["towns"]) for k in ("tune", "held_out")}
    if towns["tune"] & towns["held_out"]:
        raise ValueError("a town is on both sides of the split")
    for k in towns:
        for name, town in split[k]["recordings"].items():
            if town not in towns[k]:
                raise ValueError(f"{name} ({town}) is listed under {k}")
    if purpose not in towns:
        raise ValueError("purpose is 'tune' or 'held_out'")
    return dict(split[purpose]["recordings"])
