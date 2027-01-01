#!/usr/bin/env python3
"""Make the phone-friendly page: turnable 3D model, room views, and any rendered photos.
Usage: viewer.py house.json -o out   (run build.py first; run again after render.py to add the photos)
Output: out/index.html + out/photos/. Opening index.html needs internet for three.js."""
import argparse, base64, html, os
from house import *


def eye(h, r):
    """A standing point near a corner that is clear of furniture, looking across the room."""
    c = r["shape"].centroid
    if "view" in r: a, b = r["view"]; return a, b
    pts = []; x0, y0, x1, y1 = r["shape"].bounds; n = 9
    for i in range(1, n):
        for j in range(1, n):
            p = Point(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n)
            if r["shape"].buffer(-.25).contains(p) and not any(it["shape"].distance(p) < .22 and it["z"] < 1.7 and it["z"] + it["size"][2] > .9 for it in h["items"]) and not any(s and s[0].distance(p) < .15 for w in h["walls"] for o in w["openings"] for s in [door_swing(w, o)]): pts.append(p)
    p = max(pts, key=lambda q: q.distance(c)) if pts else c; return [p.x, p.y], [2 * c.x - p.x if p.distance(c) > .1 else c.x + 1, 2 * c.y - p.y if p.distance(c) > .1 else c.y]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("house"); ap.add_argument("-o", "--out", default="out"); a = ap.parse_args(); h = load(a.house); here = os.path.dirname(os.path.abspath(__file__)); x0, y0, x1, y1 = bounds(h)
    rooms = []; photos = {}; pj = os.path.join(a.out, "photos", "photos.json"); done = json.load(open(pj)) if os.path.exists(pj) else {}
    for r in h["rooms"]:
        if r.get("outdoor") or r.get("no_view"): continue
        e, t = eye(h, r); rooms.append({"name": r["name"], "eye": [*e, 1.55], "to": [*t, 1.05], "h": r["ceiling"], "photo": done.get(r["id"])})
    data = {"name": h["name"], "box": [x0, y0, x1, y1], "high": max(w["h"] for w in h["walls"]), "rooms": rooms, "extra": done.get("_outside", []), "roof": bool(h.get("roof"))}
    t = open(os.path.join(here, "..", "assets", "viewer.html"), encoding="utf-8").read(); g = base64.b64encode(open(os.path.join(a.out, "house.glb"), "rb").read()).decode()
    t = t.replace("@@TITLE@@", html.escape(h["name"])).replace("@@DATA@@", json.dumps(data).replace("<", "\\u003c")).replace("@@GLB@@", g); p = os.path.join(a.out, "index.html"); open(p, "w", encoding="utf-8").write(t)
    print(f"{p}: {os.path.getsize(p) / 1e6:.1f} MB, {len(rooms)} rooms, {sum(bool(r['photo']) for r in rooms)} with photos")
