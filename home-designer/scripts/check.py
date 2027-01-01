#!/usr/bin/env python3
"""Find clashes before anyone buys or builds. Usage: check.py house.json
ERROR = cannot work as drawn. WARN = works, but tell the owner."""
import sys, math, itertools
from house import *

FLAT = {"rug"}                                        # may sit under other things
UNDER_OK = {("chair", "table"), ("chair", "desk"), ("stool", "counter"), ("stool", "island"), ("chair", "island")}
WALK = {"door": .6}


def run(h):
    out = []; E = lambda m: out.append(("ERROR", m)); W = lambda m: out.append(("WARN", m))
    for w in h["walls"]:
        os = sorted(w["openings"], key=lambda o: o["at"])
        for o in os:
            if o["kind"] not in OPENINGS: E(f"{w['id']}: unknown opening '{o['kind']}'")
            if o["at"] < -.001 or o["at"] + o["w"] > w["len"] + .001: E(f"{w['id']}: {o['kind']} runs past the end of the wall ({o['at']}+{o['w']} > {w['len']:.2f})")
            if o["head"] > w["h"]: E(f"{w['id']}: {o['kind']} is taller than the wall")
        for a, b in zip(os, os[1:]):
            if a["at"] + a["w"] > b["at"] + .001 and a["head"] > b["sill"] and b["head"] > a["sill"]: E(f"{w['id']}: two openings overlap")
    for a, b in itertools.combinations(h["rooms"], 2):
        if a["shape"].intersection(b["shape"]).area > .02: E(f"rooms {a['name']} and {b['name']} overlap")
    solid = [i for i in h["items"] if i["type"] not in FLAT]
    walls = [(w, LineString([w["a"], w["b"]]).buffer(w["t"] / 2 - .012, cap_style=2)) for w in h["walls"]]
    for it in solid:
        z0, z1 = it["z"], it["z"] + it["size"][2]
        r = room(h, it["room"])
        if r and z1 > r["ceiling"] + .005: E(f"{it['id']} is taller than the ceiling in {r['name']} ({z1:.2f} > {r['ceiling']:.2f} m)")
        for w, s in walls:
            a = it["shape"].intersection(s).area
            if a > .002 and z0 < w["h"]: E(f"{it['id']} goes into wall {w['id']} (about {a / max(it['size'][:2]) * 1000:.0f} mm)")
        for w in h["walls"]:
            for o in w["openings"]:
                p, q, u = opening_xy(w, o); zone = LineString([p, q]).buffer(.45 if o["kind"] != "window" else .12, cap_style=2)
                if it["type"] in ("curtain",): continue
                hit = it["shape"].intersection(zone).area > .01 and z1 > o["sill"] + .02 and z0 < o["head"]
                if hit: (E if o["kind"] in ("door", "gap", "slide") else W)(f"{it['id']} blocks the {o['kind']} in {w['id']}")
                s = door_swing(w, o)
                if s and not hit and z0 < 2 and it["shape"].intersection(s[0]).area > .01: E(f"door in {w['id']} hits {it['id']} when it opens")
    for a, b in itertools.combinations(solid, 2):
        if (a["type"], b["type"]) in UNDER_OK or (b["type"], a["type"]) in UNDER_OK: continue
        if a["z"] + a["size"][2] <= b["z"] + .003 or b["z"] + b["size"][2] <= a["z"] + .003: continue
        v = a["shape"].intersection(b["shape"]).area
        if v > .002: E(f"{a['id']} and {b['id']} overlap by {v:.3f} m2")
    # ---- clear floor in front of things people stand at
    for it in solid:
        need = it.get("front", {"wardrobe": .6, "fridge": .75, "counter": .9, "toilet": .55, "basin": .6, "washer": .6, "bed": 0}.get(it["type"], 0))
        if not need: continue
        w, d = it["size"][:2]; x, y = it["at"]
        z = affinity.rotate(sbox(x - w / 2 + .03, y + d / 2 + .005, x + w / 2 - .03, y + d / 2 + need), it["rot"], origin=(x, y))
        for o in solid:
            if o is not it and o["z"] < 1.2 and o["type"] not in ("chair", "stool") and z.intersection(o["shape"]).area > .02:
                gap = it["shape"].distance(o["shape"]); W(f"only {gap * 1000:.0f} mm in front of {it['id']} (to {o['id']}); {need * 1000:.0f} mm is comfortable")
        for wl, s in walls:
            if z.intersection(s).area > .02: W(f"only {it['shape'].distance(s) * 1000:.0f} mm in front of {it['id']} (to wall {wl['id']}); {need * 1000:.0f} mm is comfortable")
    # ---- points hidden by furniture: the mistake that costs hacking later
    for p in h["points"]:
        if not p["room"]: W(f"point {p['id']} ({p['kind']}) is not in any room")
        if p["kind"] in WALL_KINDS:
            near = min((LineString([w["a"], w["b"]]).distance(Point(p["at"])) - w["t"] / 2 for w in h["walls"]), default=9)
            if near > .12: W(f"point {p['id']} ({p['kind']}) is {near:.2f} m away from any wall")
            for it in solid:
                if it["type"] in ("curtain", "counter") and p["z"] > it["z"] + it["size"][2]: continue
                if p.get("inside") == it["id"] or it["type"] == "shower": continue                # planned inside this cabinet on purpose
                if it["room"] == p["room"] and it["shape"].buffer(.07).contains(Point(p["at"])) and it["z"] - .02 < p["z"] < it["z"] + it["size"][2] + .02:
                    (E if p["kind"] in ("switch", "db", "wallfan", "aircon") else W)(f"{p['kind']} {p['id']} is hidden behind {it['id']}; move one of them, or set \"inside\" if that is intended")
        if p["kind"] in ("fan", "fanlight"):
            R = p.get("size", 1.2) / 2; r = room(h, p["room"]); blade = p.get("blade_z", p["z"] - .3)
            if blade < 2.1: E(f"fan {p['id']}: blades at {blade:.2f} m; keep them 2.1 m or higher")
            if r:
                g = r["shape"].exterior.distance(Point(p["at"])) - R
                if g < .3: W(f"fan {p['id']}: blade tip only {g * 1000:.0f} mm from a wall; many makers ask for 450 to 600 mm")
            for it in solid:
                if it["z"] + it["size"][2] > blade - .15:
                    g = it["shape"].distance(Point(p["at"])) - R
                    if g < .25: W(f"fan {p['id']}: blade tip only {max(g, 0) * 1000:.0f} mm from {it['id']}")
                if it["type"] in ("loftbed", "bunkbed") and it["shape"].distance(Point(p["at"])) < R + .6: E(f"fan {p['id']} is within reach of {it['id']}")
            for q in h["points"]:
                if q["kind"] == "lamp" and q["room"] == p["room"] and math.dist(q["at"], p["at"]) < R + .25: W(f"lamp {q['id']} is close to the blades of fan {p['id']}; expect flicker")
    # ---- every room can be lit and switched
    for r in h["rooms"]:
        if r.get("outdoor") or r.get("skip_checks"): continue
        ps = [p for p in h["points"] if p["room"] == r["id"]]
        if h["points"]:
            if not any(p["kind"] in ("lamp", "fanlight", "walllamp") for p in ps): W(f"{r['name']} has no lamp point")
            if not any(p["kind"].startswith("socket") for p in ps) and "bath" not in r["id"].lower(): W(f"{r['name']} has no socket")
    return out


if __name__ == "__main__":
    h = load(sys.argv[1] if len(sys.argv) > 1 else "house.json"); res = run(h)
    for k, m in sorted(res): print(f"{k:5}  {m}")
    e = sum(k == "ERROR" for k, _ in res); print(f"\n{e} error(s), {len(res) - e} warning(s), {len(h['rooms'])} rooms, {len(h['items'])} items, {len(h['points'])} points")
    sys.exit(1 if e else 0)
