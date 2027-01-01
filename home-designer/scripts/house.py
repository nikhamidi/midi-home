"""Shared helpers: load house.json and do plan geometry.

Plan coordinates are metres, x to the right and y DOWN the page, like a printed
floor plan. Heights (z) go up from finished floor level. 3D coordinates are
X = x, Y = -y, Z = z.
"""
import json, math, sys
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely import affinity

WALL_KINDS = {"socket", "socket2", "switch", "wallfan", "aircon", "heater", "data", "db", "meter", "water", "walllamp"}
CEIL_KINDS = {"lamp", "fan", "fanlight"}
OPENINGS = {"door", "window", "slide", "gap"}


def load(path):
    with open(path, encoding="utf-8") as fh:
        h = json.load(fh)
    for key in ("name", "rooms", "walls"):
        if key not in h:
            sys.exit(f"house.json needs '{key}'")
    h.setdefault("items", []); h.setdefault("points", []); h.setdefault("ceiling", 2.7)
    h.setdefault("units", "m"); h.setdefault("finishes", {})
    ids = [r["id"] for r in h["rooms"]]
    if len(ids) != len(set(ids)):
        sys.exit("room ids must be unique")
    for r in h["rooms"]:
        if "rect" in r:
            x0, y0, x1, y1 = r["rect"]; r["poly"] = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
        r.setdefault("name", r["id"]); r.setdefault("ceiling", h["ceiling"]); r["shape"] = Polygon(r["poly"])
    for i, w in enumerate(h["walls"]):
        w.setdefault("id", f"w{i+1}"); w.setdefault("t", 0.1); w.setdefault("h", h["ceiling"]); w.setdefault("openings", [])
        w["len"] = math.dist(w["a"], w["b"])
        for o in w["openings"]:
            o.setdefault("sill", 0.9 if o["kind"] == "window" else 0); o.setdefault("head", 2.1)
    for i, it in enumerate(h["items"]):
        it.setdefault("id", f"{it['type']}{i+1}"); it.setdefault("rot", 0); it.setdefault("z", 0); it["shape"] = footprint(it)
        it.setdefault("room", room_at(h, *it["at"]))
    for i, p in enumerate(h["points"]):
        p.setdefault("id", str(i + 1)); p.setdefault("status", "new"); p.setdefault("for", ""); p.setdefault("feed", "")
        p.setdefault("room", room_at(h, *p["at"]))
        p.setdefault("z", {"switch": 1.35, "socket": .3, "socket2": .3, "data": .3, "aircon": 2.3, "wallfan": 2.0, "db": 1.8, "meter": 1.6, "heater": 1.9, "walllamp": 1.8}.get(p["kind"], h["ceiling"]))
    return h


def footprint(it):
    w, d = it["size"][:2]; x, y = it["at"]
    return affinity.rotate(sbox(x - w / 2, y - d / 2, x + w / 2, y + d / 2), it.get("rot", 0), origin=(x, y))   # y is down, so + is clockwise on the page


def room_at(h, x, y):
    best = min(h["rooms"], key=lambda r: r["shape"].distance(Point(x, y)))
    return best["id"] if best["shape"].distance(Point(x, y)) < .3 else ""


def room(h, rid):
    return next((r for r in h["rooms"] if r["id"] == rid), None)


def edges(r):
    """Room sides as seen from inside: (left point, right point, unit vector along, unit vector into room)."""
    p = list(r["shape"].exterior.coords)[:-1]; c = r["shape"]; out = []
    for a, b in zip(p, p[1:] + p[:1]):
        L = math.dist(a, b)
        if L < .05: continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); m = ((a[0] + b[0]) / 2 + n[0] * .01, (a[1] + b[1]) / 2 + n[1] * .01)
        if not c.contains(Point(m)): n = (-n[0], -n[1])
        f = (-n[0], -n[1]); right = (-f[1], f[0])            # facing the wall, what is on your right
        if u[0] * right[0] + u[1] * right[1] < 0: a, b, u = b, a, (-u[0], -u[1])
        out.append((a, b, u, n, L))
    return out


def along(a, u, n, x, y):
    """Distance along a room side and distance into the room."""
    dx, dy = x - a[0], y - a[1]
    return dx * u[0] + dy * u[1], dx * n[0] + dy * n[1]


def openings_on(h, a, u, n, L):
    """Openings of every wall that runs along this room side -> (kind, from, to, sill, head, wall, opening)."""
    out = []
    for w in h["walls"]:
        wu = ((w["b"][0] - w["a"][0]) / w["len"], (w["b"][1] - w["a"][1]) / w["len"])
        if abs(wu[0] * u[1] - wu[1] * u[0]) > .02: continue
        _, off = along(a, u, n, *w["a"])
        if abs(off) > w["t"] / 2 + .08: continue
        for o in w["openings"]:
            s = [along(a, u, n, w["a"][0] + wu[0] * v, w["a"][1] + wu[1] * v)[0] for v in (o["at"], o["at"] + o["w"])]
            lo, hi = max(0, min(s)), min(L, max(s))
            if hi - lo > .02: out.append((o["kind"], lo, hi, o["sill"], o["head"], w, o))
    return out


def wall_offset(h, a, u, n):
    """How far the finished wall face stands inside the room outline (rooms may be drawn to wall centres)."""
    best = 0
    for w in h["walls"]:
        wu = ((w["b"][0] - w["a"][0]) / w["len"], (w["b"][1] - w["a"][1]) / w["len"])
        if abs(wu[0] * u[1] - wu[1] * u[0]) > .02: continue
        d = along(a, u, n, *w["a"])[1]
        if abs(d) < w["t"] / 2 + .03: best = max(best, d + w["t"] / 2)
    return best


def insets(h, r, a, b):
    """Distance from each end of a room side to the real corner (wall face to wall face)."""
    out = []
    for p in (a, b):
        best = 0
        for c, d, u, n, L in edges(r):
            if {tuple(c), tuple(d)} != {tuple(a), tuple(b)} and min(math.dist(p, c), math.dist(p, d)) < .01: best = max(best, wall_offset(h, c, u, n))
        out.append(best)
    return out


def photo_eye(h, r):
    """The most open standing point in a room, for 360 photos, and where to look first."""
    if "photo" in r: return r["photo"]
    x0, y0, x1, y1 = r["shape"].bounds; best = None; n = 14; tall = [it["shape"] for it in h["items"] if it["z"] < 1.7 and it["z"] + it["size"][2] > .9]; low = [it["shape"] for it in h["items"] if it["z"] < .3 and it["z"] + it["size"][2] > .1]
    tall += [LineString([s[1], s[2]]).buffer(.05) for w in h["walls"] for o in w["openings"] for s in [door_swing(w, o)] if s]   # open door leaves
    c = r["shape"].centroid
    for i in range(1, n):
        for j in range(1, n):
            p = Point(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n)
            if not r["shape"].contains(p): continue
            s = min([r["shape"].exterior.distance(p), 1.1] + [t.distance(p) for t in tall]) + .35 * min([.5] + [t.distance(p) for t in low]) - .03 * p.distance(c)
            if best is None or s > best[0]: best = (s, p)
    p = best[1]; mine = [it for it in h["items"] if it["room"] == r["id"] and it["type"] not in ("rug", "curtain")]; tot = sum(math.prod(it["size"][:3]) for it in mine) or 1; pick = None
    for k in range(24):                                    # look the long way, towards the furniture
        a = k * math.pi / 12; d = (math.cos(a), math.sin(a)); ray = LineString([p, (p.x + d[0] * 30, p.y + d[1] * 30)]).intersection(r["shape"]); far = min(4.5, ray.length)
        seen = sum(math.prod(it["size"][:3]) for it in mine if (v := (it["at"][0] - p.x, it["at"][1] - p.y)) and v[0] * d[0] + v[1] * d[1] > .8 * math.hypot(*v)) / tot
        if pick is None or far * (.35 + seen) > pick[0]: pick = (far * (.35 + seen), d)
    return [p.x, p.y], [p.x + pick[1][0], p.y + pick[1][1]]


def opening_xy(w, o):
    u = ((w["b"][0] - w["a"][0]) / w["len"], (w["b"][1] - w["a"][1]) / w["len"])
    p = [(w["a"][0] + u[0] * v, w["a"][1] + u[1] * v) for v in (o["at"], o["at"] + o["w"])]
    return p[0], p[1], u


def door_swing(w, o):
    """Quarter circle swept by a hinged door, or None."""
    if o["kind"] != "door": return None
    p, q, u = opening_xy(w, o); hinge, tip = (p, q) if o.get("hinge", "start") == "start" else (q, p)
    side = 1 if o.get("swing", "left") == "right" else -1    # walking from wall start to wall end
    nrm = (-u[1] * side, u[0] * side); d = ((tip[0] - hinge[0]), (tip[1] - hinge[1]))
    pts = [hinge] + [(hinge[0] + d[0] * math.cos(t) + nrm[0] * o["w"] * math.sin(t), hinge[1] + d[1] * math.cos(t) + nrm[1] * o["w"] * math.sin(t)) for t in [math.pi / 2 * i / 12 for i in range(13)]]
    return Polygon(pts), hinge, pts[-1]


def fmt(h, m):
    if h.get("units") == "ft":
        i = round(m / .0254); return f"{i // 12}' {i % 12}\""
    return f"{m * 1000:.0f} mm" if m < 1 else f"{m:.2f} m"


def bounds(h):
    xs, ys = [], []
    for r in h["rooms"]:
        for x, y in r["poly"]: xs.append(x); ys.append(y)
    for w in h["walls"]:
        for x, y in (w["a"], w["b"]): xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)
