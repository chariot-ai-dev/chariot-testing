"""How far can the chair drive on? The chair's rectangle swept along its motion, against true objects and against reported boxes.
Definitions: README.md, 'Clearance'. Needs numpy only."""
import json
import math

import numpy as np

import scenes as S

STEP, MOST = 0.01, 4.0


def rectangle(path):
    """(front, rear, half width) in m from the chair's limits file (chariot config/geometry/limits/safety_limits.json)"""
    with open(path) as fh:
        d = json.load(fh)["driving"]
    return d["front_m"], d["rear_m"], d["side_m"]


def onward(pose, curvature, most=MOST, step=STEP):
    """the poses the chair passes when it drives on from pose: n x 3, the first is pose itself"""
    s = np.arange(int(round(most / step)) + 1) * step
    a = pose[2] + curvature * s
    if abs(curvature) < 1e-9:
        return np.stack([pose[0] + s * math.cos(pose[2]), pose[1] + s * math.sin(pose[2]), a], 1)
    return np.stack([pose[0] + (np.sin(a) - math.sin(pose[2])) / curvature, pose[1] - (np.cos(a) - math.cos(pose[2])) / curvature, a], 1)


def touches(poses, rect, polygon):
    """does the rectangle at each pose touch the convex polygon? (separating axes)"""
    front, rear, side = rect
    c, s = np.cos(poses[:, 2])[:, None], np.sin(poses[:, 2])[:, None]
    d = polygon[None] - poses[:, None, :2]
    x, y = c * d[..., 0] + s * d[..., 1], -s * d[..., 0] + c * d[..., 1]    # the polygon as the chair sees it
    hit = (x.min(1) <= front) & (x.max(1) >= -rear) & (y.min(1) <= side) & (y.max(1) >= -side)
    k = np.nonzero(hit)[0]
    if len(k):
        p = np.stack([x[k], y[k]], -1)
        e = np.roll(p, -1, 1) - p
        n = np.stack([e[..., 1], -e[..., 0]], -1)                          # outward normals of a counter-clockwise polygon
        box = np.array([[front, side], [-rear, side], [-rear, -side], [front, -side]])
        nearest = np.einsum("kne,ce->knc", n, box).min(2)
        hit[k] = (nearest <= (p * n).sum(-1) + 1e-12).all(1)
    return hit


def first(poses, rect, polygon):
    """length driven until the rectangle touches the polygon; inf if it does not"""
    k = np.nonzero(touches(poses, rect, polygon))[0]
    return k[0] * STEP if len(k) else math.inf


def free(poses, rect, polygons):
    return min([MOST] + [first(poses, rect, p) for p in polygons])


def nearest_point(p, polygon):
    """the point of a convex polygon nearest to p, and its distance; p itself and 0 when p is inside"""
    d = float(S.point_to_polygon(p, polygon)[0])
    if d == 0.0:
        return np.asarray(p, float), 0.0
    e = np.roll(polygon, -1, 0) - polygon
    t = np.clip(((p - polygon) * e).sum(1) / (e * e).sum(1), 0, 1)
    q = polygon + t[:, None] * e
    return q[np.hypot(*(q - p).T).argmin()], d


def placed(box, p, near):
    """the footprint of a reported box, moved towards p until its near surface is at the reported distance from p"""
    f = S.footprint(dict(box, kind="box"))
    q, d = nearest_point(np.asarray(p, float), f)
    return f if d == 0.0 else f + (np.asarray(p) - q) * (1.0 - near / d)
