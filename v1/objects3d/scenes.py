"""Level 0: drawn scenes for the side objects, with exact truth. Needs numpy only.

A scene is upright posts and boxes on flat ground and a path of the chair past them. render() draws one label image per
view and frame (0 = nothing, else a number that is random in each image, so it gives no identity away).
Ground frame: x, y in metres, z up from the ground. A pose is (x, y, yaw). Yaw in radians, counter-clockwise."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, SPEED = 5.0, 1.0


def rot(yaw, pitch):
    """columns: forward, left, up of a camera, in the chair's axes"""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    return np.array([[cy * cp, -sy, -cy * sp], [sy * cp, cy, -sy * sp], [sp, 0.0, cp]])


def rig(name, path=os.path.join(HERE, "rigs.json")):
    """The eight views of a rig: dicts of pos, R, f, w, h"""
    with open(path) as fh:
        d = json.load(fh)
    n, out = d["network_view"], []
    for side in (1, -1):
        for where in ("front", "rear"):
            x, y, z = d[name][where]
            s = d["side_views"][where]
            for yaw, pitch, w, h in ((d["yaw_deg"][where], d["pitch_deg"], n["w"], n["h"]), (s["yaw_deg"], s["pitch_deg"], s["w"], s["h"])):
                out.append(dict(pos=np.array([x, side * y, z]), R=rot(side * math.radians(yaw), math.radians(pitch)), f=n["f"], w=w, h=h, cam=f"{where}{side}"))
    return out


def footprint(o, n=16):
    """the corners of an object's footprint, counter-clockwise"""
    if o["kind"] == "post":
        a = np.arange(n) * 2 * math.pi / n
        return np.stack([o["x"] + o["l"] / 2 * np.cos(a), o["y"] + o["l"] / 2 * np.sin(a)], 1)
    c, s = math.cos(o["yaw"]), math.sin(o["yaw"])
    p = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]) * [o["l"] / 2, o["w"] / 2]
    return p @ np.array([[c, s], [-s, c]]) + [o["x"], o["y"]]


def point_to_polygon(p, poly):
    """distance from points to a convex counter-clockwise polygon, 0 inside"""
    p, a = np.atleast_2d(p)[:, None], poly[None]
    e = np.roll(poly, -1, 0)[None] - a
    t = np.clip(((p - a) * e).sum(-1) / (e * e).sum(-1), 0, 1)
    d = np.linalg.norm(p - a - t[..., None] * e, axis=-1).min(1)
    inside = (e[..., 0] * (p - a)[..., 1] - e[..., 1] * (p - a)[..., 0] >= 0).all(1)
    return np.where(inside, 0.0, d)


def polygon_gap(a, b):
    """distance between two convex polygons, 0 when they overlap"""
    for p, q in ((a, b), (b, a)):
        n = np.roll(p, -1, 0) - p
        n = np.stack([n[:, 1], -n[:, 0]], 1)
        if ((q @ n.T).min(0) > (p * n).sum(1) + 1e-12).any():
            return float(min(point_to_polygon(a, b).min(), point_to_polygon(b, a).min()))
    return 0.0


def make_path(rng, length=8.0):
    n = int(length / SPEED * FPS) + 1
    s = np.arange(n) * SPEED / FPS
    k = 0.0 if rng.random() < 0.5 else rng.choice([-1, 1]) / rng.uniform(5, 20)
    if k == 0:
        return np.stack([s, 0 * s, 0 * s], 1)
    return np.stack([np.sin(k * s) / k, (1 - np.cos(k * s)) / k, k * s], 1)


def make_object(rng):
    if rng.random() < 0.3:
        d = 2 * rng.uniform(0.04, 0.15)
        return dict(kind="post", l=d, w=d, h=rng.uniform(1.0, 2.5), yaw=0.0)
    l, w = rng.uniform(0.3, 2.0), rng.uniform(0.2, 0.8)
    return dict(kind="box", l=max(l, w), w=min(l, w), h=rng.uniform(0.3, 1.8), yaw=rng.uniform(0, math.pi))


def make_scene(seed):
    """dict(path N x 3, objects): 3 to 6 single objects and one touching pair (their 'pair' is 1)"""
    rng = np.random.default_rng(seed)
    path, objs = make_path(rng), []

    def place(group):
        for _ in range(400):
            i = rng.integers(len(path))
            side, d = rng.choice([-1, 1]), rng.uniform(1.0, 6.8)
            x, y, h = path[i]
            for k, o in enumerate(group):
                o["x"], o["y"] = x - side * d * math.sin(h) + o["dx"], y + side * d * math.cos(h) + o["dy"]
            f = [footprint(o) for o in group]
            near = [point_to_polygon(path[:, :2], p).min() for p in f]
            if min(near) >= 1.0 and max(near) <= 6.0 and all(polygon_gap(p, footprint(q)) > 0.3 for p in f for q in objs):
                objs.extend(group)
                return
    for _ in range(rng.integers(3, 7)):
        place([dict(make_object(rng), dx=0.0, dy=0.0, pair=0)])
    a, b = dict(make_object(rng), kind="box", pair=1, dx=0.0, dy=0.0), dict(make_object(rng), pair=1)
    a["l"], a["w"] = max(a["l"], 0.3), max(a["w"], 0.2)
    b["yaw"] = a["yaw"]                                                    # side by side along a's long axis
    r = (a["l"] + b["l"]) / 2 + rng.uniform(0.0, 0.03)
    b["dx"], b["dy"] = r * math.cos(a["yaw"]), r * math.sin(a["yaw"])
    place([a, b])
    for i, o in enumerate(objs):
        o["id"] = i + 1
        del o["dx"], o["dy"]
    return dict(seed=seed, path=path, objects=objs)


def make_scene_ahead(seed):
    """The chair drives towards one object ('ahead') and stops 1.0 to 1.5 m before it; one or two others stand beside the path"""
    rng = np.random.default_rng([seed, 2])
    while True:
        path = make_path(rng)
        x, y, a = path[-1]
        o = dict(make_object(rng), pair=0, ahead=True)
        want, side = rng.uniform(1.0, 1.5), rng.uniform(-0.4, 0.4)

        def put(d):
            o.update(x=x + d * math.cos(a) - side * math.sin(a), y=y + d * math.sin(a) + side * math.cos(a))
            return point_to_polygon(path[:, :2], footprint(o))
        lo, hi = 0.0, 4.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if put(mid)[-1] < want else (lo, mid)
        d = put(hi)
        if abs(d[-1] - want) < 1e-6 and d.argmin() == len(path) - 1:
            break
    objs = [o]
    for _ in range(rng.integers(1, 3)):
        for _ in range(200):
            q, i, s, r = dict(make_object(rng), pair=0, ahead=False), rng.integers(len(path)), rng.choice([-1, 1]), rng.uniform(1.0, 5.0)
            q.update(x=path[i, 0] - s * r * math.sin(path[i, 2]), y=path[i, 1] + s * r * math.cos(path[i, 2]))
            f = footprint(q)
            if point_to_polygon(path[:, :2], f).min() >= 1.0 and all(polygon_gap(f, footprint(p)) > 0.3 for p in objs):
                objs.append(q)
                break
    for i, q in enumerate(objs):
        q["id"] = i + 1
    return dict(seed=seed, path=path, objects=objs)


def camera_in_world(view, pose):
    c, s = math.cos(pose[2]), math.sin(pose[2])
    H = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    return H @ view["pos"] + [pose[0], pose[1], 0], H @ view["R"]


def _hit(o, pos, D):
    """distance along the rays D (N x 3) from pos to an upright object; inf where they miss"""
    c, s = math.cos(o["yaw"]), math.sin(o["yaw"])
    q = pos[:2] - [o["x"], o["y"]]
    ax, ay = c * q[0] + s * q[1], -s * q[0] + c * q[1]
    dx, dy = c * D[:, 0] + s * D[:, 1], -s * D[:, 0] + c * D[:, 1]
    with np.errstate(all="ignore"):
        z = np.sort(np.stack([-pos[2] / D[:, 2], (o["h"] - pos[2]) / D[:, 2]]), 0)
        if o["kind"] == "post":
            A, B, C = dx * dx + dy * dy, ax * dx + ay * dy, ax * ax + ay * ay - (o["l"] / 2) ** 2
            q = np.sqrt(B * B - A * C)
            lo, hi = np.maximum((-B - q) / A, z[0]), np.minimum((-B + q) / A, z[1])
        else:
            x = np.sort(np.stack([(-o["l"] / 2 - ax) / dx, (o["l"] / 2 - ax) / dx]), 0)
            y = np.sort(np.stack([(-o["w"] / 2 - ay) / dy, (o["w"] / 2 - ay) / dy]), 0)
            lo, hi = np.maximum(np.maximum(x[0], y[0]), z[0]), np.minimum(np.minimum(x[1], y[1]), z[1])
        return np.where((hi >= lo) & (lo > 0), lo, np.inf)


def draw(view, pose, objects, rng=None, px=0.0):
    """The label image with the objects' own ids. px: each object's mask is shifted and grown at random, about px together."""
    pos, R = camera_in_world(view, pose)
    w, h, f = view["w"], view["h"], view["f"]
    lab, best = np.zeros((h, w), np.uint8), np.full((h, w), np.inf)
    for o in objects:
        r = o["l"] / 2 if o["kind"] == "post" else math.hypot(o["l"], o["w"]) / 2
        g = np.array([[o["x"] + a * r, o["y"] + b * r, z] for a in (-1, 1) for b in (-1, 1) for z in (0.0, o["h"])])
        q = (g - pos) @ R
        m = 8.0 / f                                                        # out of view: every corner beyond one side of the image
        X, Y, Z, tu, tv = q[:, 0], q[:, 1], q[:, 2], w / 2 / f + m, h / 2 / f + m
        if (X <= 0.02).all() or (Y > tu * X).all() or (Y < -tu * X).all() or (Z > tv * X).all() or (Z < -tv * X).all():
            continue
        jitter = np.zeros(3) if rng is None or px == 0 else rng.normal(0, px / math.sqrt(2), 3)
        if (q[:, 0] > 0.02).all():
            u, v = w / 2 - f * q[:, 1] / q[:, 0], h / 2 - f * q[:, 2] / q[:, 0]
            u0, u1 = max(0, int(u.min() - 5)), min(w, int(u.max() + 6))
            v0, v1 = max(0, int(v.min() - 5)), min(h, int(v.max() + 6))
            if u0 >= u1 or v0 >= v1:
                continue
            centre, half = np.array([(u.min() + u.max()) / 2, (v.min() + v.max()) / 2]), np.array([np.ptp(u), np.ptp(v)]) / 2
        else:
            u0, u1, v0, v1, centre, half = 0, w, 0, h, np.array([w / 2, h / 2]), np.array([w / 2, h / 2])
        grow = np.maximum(half, 2.0) / np.maximum(np.maximum(half, 2.0) + jitter[2], 0.5)
        U, V = np.meshgrid(np.arange(u0, u1) + 0.5, np.arange(v0, v1) + 0.5)
        U, V = centre[0] + (U - centre[0] - jitter[0]) * grow[0], centre[1] + (V - centre[1] - jitter[1]) * grow[1]
        D = np.stack([np.ones(U.size), -(U.ravel() - w / 2) / f, -(V.ravel() - h / 2) / f], 1) @ R.T
        t = _hit(o, pos, D).reshape(U.shape)
        win, wl = best[v0:v1, u0:u1], lab[v0:v1, u0:u1]
        m = t < win
        win[m], wl[m] = t[m], o["id"]
    return lab


def anonymous(lab, rng, merge=()):
    """-> (label image with random numbers, {number: true id}). merge: ids drawn as one object, under the first id."""
    out, names = np.zeros_like(lab), {}
    lab = np.where(np.isin(lab, merge), merge[0], lab) if len(merge) else lab
    ids = [i for i in np.unique(lab) if i]
    for new, i in zip(rng.permutation(np.arange(1, len(ids) + 1)), ids):
        out[lab == i] = new
        names[int(new)] = int(i)
    return out, names
