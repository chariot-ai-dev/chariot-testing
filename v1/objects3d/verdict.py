"""Judges a level 0 run by the bars and by the rule for the ground contact. Reads the result files of level0.py, decides nothing by hand.
python3 verdict.py FILES... Definitions: README.md, 'Verdict'. Needs numpy only."""
import json
import sys

import level0 as L

MARGIN = 0.01
MOMENTS = {"0s": 40, "1s": 35, "2s": 30}
FALSE_CLEAR, TOO_FAR = {"0s": 0.02, "1s": 0.02, "2s": 0.05}, {"1s": 0.05, "2s": 0.05}


def label(r):
    """the case with its signs; the two mirror images of the worst case are one case"""
    t, y = r.get("turn", 0), r.get("yaw_sign", 0)
    s = "".join(f" {n}{v:+d}" for n, v in (("pitch", r.get("sign", 0)), ("heading", t), ("yaw", y)) if v and not t * y)
    return r["case"] + s if not t * y else f"{r['case']} pitch{r.get('sign', 0):+d} heading and yaw {'opposite' if t * y < 0 else 'alike'}"


def groups(results):
    """(ahead, case, contact) -> the results that belong together"""
    out = {}
    for r in results:
        out.setdefault((r.get("ahead", False), label(r), r.get("contact") or 0), []).append(r)
    return out


def false_clear(x, budget):
    return x[budget]["own"] - x["free"] > 0.10 + 1e-9


def bad_objects(x, budget, in_the_way):
    """objects seen in more than 5 frames up to that moment and missing or reported more than 0.10 m too far -> (bad, asked)"""
    o = [y for y in x["objects"] if y["visible"] > 5 and (y["at"] < L.C.MOST or not in_the_way)]
    return sum(not y["found"] or y[budget] > 0.10 for y in o), len(o)


def line(bar, k, n, most):
    return dict(bar=bar, count=k, of=n, share=round(k / n, 4) if n else None, upper95=L.upper95(k, n) if n else None, most=most, met=bool(n and k <= most * n + 1e-9))


def new_bars(rs, budget):
    """clearance: only scenes ahead"""
    out, clear = [], [x for r in rs for x in r["clear"]]
    for m, f in MOMENTS.items():
        g = [x for x in clear if x["frame"] == f]
        out.append(line(f"false clear {m}", sum(false_clear(x, budget) for x in g), len(g), FALSE_CLEAR[m]))
        if m in TOO_FAR:
            c = [bad_objects(x, budget, True) for x in g]
            out.append(line(f"missing or too far in the way {m}", sum(a for a, _ in c), sum(b for _, b in c), TOO_FAR[m]))
    return out


def old_bars(rs, budget, ahead):
    """the bars of the first three records, radial: of the boxes found, at most 5 % reported more than 0.10 m too far"""
    out = []
    for k, m in (("fit", "after"), ("early1", "1s"), ("early2", "2s")):
        v = [x for r in rs for x in r["rows"][k] if x["found"] and (x["ahead"] and x["frames"] > 5 if ahead else x["bearing_deg"] >= 20.0)]
        e = [x["near_reported"] if budget == rs[0]["budget"].split(",")[0] else x["alt"][budget]["near_reported"] for x in v]
        out.append(line(f"radial too far {m}", sum(y > 0.10 for y in e), len(e), 0.05))
    return out


def noise_bars(rs, ahead):
    """the fit with noise only, after the pass: the other bars of the first records"""
    v = [x for r in rs for x in r["rows"]["fit"] if not ahead or x["ahead"] and x["frames"] > 5]
    s = L.B.summary(v, 0, 0.0 if ahead else 20.0)
    names = ("near_within_20cm", "in_ellipse", "no_box") + (() if ahead else ("pair_ok",))
    return [dict(bar=f"noise only: {n}", share=round(s[n], 4) if s[n] is not None else None, allowed=L.B.BARS[n], met=L.B.passes(s)[n]) for n in names]


def compare(old, new, budget, ahead):
    """the rule for the contact: on the same scenes, at each moment, does the new contact fail in more scenes than the old, by over 1 % of the case's scenes?
    A scene fails by a false clear, or by an object missing or too far (ahead: in the way; beside: any). Beside the path the moments
    are the frames asked, one a second; 'any' = at any of them, printed and not judged (ok None)."""
    a, b = ({(x["seed"], x["frame"]): x for r in rs for x in r["clear"]} for rs in (old, new))
    assert a.keys() == b.keys(), "not the same scenes"
    assert len(a) == sum(len(r["clear"]) for r in old) and len(b) == sum(len(r["clear"]) for r in new), "a scene is counted twice"
    out, scenes = [], len({s for s, _ in a})
    for what, fails in (("false clear", lambda x: false_clear(x, budget)), ("missing or too far", lambda x: bad_objects(x, budget, ahead)[0] > 0)):
        for m, f in (MOMENTS.items() if ahead else [(f"frame {f}", f) for f in sorted({f for _, f in a})] + [("any", None)]):
            p, q = ({s for (s, g), x in d.items() if f in (None, g) and fails(x)} for d in (a, b))
            out.append(dict(what=what, at=m, scenes=scenes, old=len(p), new=len(q), only_old=sorted(p - q), only_new=sorted(q - p), net=len(q) - len(p), ok=None if f is None else len(q) - len(p) <= MARGIN * scenes + 1e-9))
    return out


def verdict(results):
    g, bars, contact = groups(results), [], []
    for (ahead, case, c), rs in sorted(g.items(), key=lambda x: (not x[0][0], x[0][1], x[0][2])):
        for budget in rs[0]["budget"].split(","):
            rows = (new_bars(rs, budget) if ahead else []) + old_bars(rs, budget, ahead)
            if len(rs) > 1:                                                # each half by itself: printed, not judged
                for r in rs:
                    bars += [dict(x, ahead=ahead, case=case, contact=c, budget=budget, half=f"heading{r['turn']:+d} yaw{r['yaw_sign']:+d}", met=None) for x in new_bars([r], budget)] if ahead else []
            bars += [dict(x, ahead=ahead, case=case, contact=c, budget=budget) for x in rows]
            if c and (ahead, case, 0) in g:
                contact += [dict(x, ahead=ahead, case=case, budget=budget) for x in compare(g[ahead, case, 0], rs, budget, ahead)]
        if case == "noise":
            bars += [dict(x, ahead=ahead, case=case, contact=c) for x in noise_bars(rs, ahead)]
    judged = [x for x in bars if x["met"] is not None]
    return dict(bars=bars, contact=contact, all_bars_met={str(c): all(x["met"] for x in judged if x["contact"] == c) for c in sorted({x["contact"] for x in judged})},
                failed=[x for x in judged if not x["met"]], new_contact_adopted=bool(contact) and all(x["ok"] for x in contact if x["ok"] is not None))


if __name__ == "__main__":
    print(json.dumps(verdict(L.joined(sys.argv[1:])), indent=1))
