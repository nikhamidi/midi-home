"""Parametric furniture. Every maker returns [(Sculta expression, finish), ...] in the
item's own frame: origin at the footprint centre on the floor, front towards -Y.
Add a new type by writing a function called t_<type>(w, d, h, it)."""
import math


def g(v):
    s = f"{v:.4f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s


def B(x0, x1, y0, y1, z0, z1, m, r=0):
    if min(x1 - x0, y1 - y0, z1 - z0) < .0005: return None      # too small for this item size: skipped by make()
    e = f"box({g(x1 - x0)},{g(y1 - y0)},{g(z1 - z0)},at=({g((x0 + x1) / 2)},{g((y0 + y1) / 2)},{g((z0 + z1) / 2)}))"
    lim = .45 * min(x1 - x0, y1 - y0, z1 - z0); r = min(r, lim)
    return (e + (f" | bevel(all,{g(r)},segs=2)" if r > .002 else ""), m)


def Cy(x, y, z0, z1, r, m, r2=None, segs=32):
    return ((f"cyl({g(r)},{g(z1 - z0)},segs={segs}" if r2 is None else f"cone({g(r)},{g(r2)},{g(z1 - z0)},segs={segs}") + f",at=({g(x)},{g(y)},{g((z0 + z1) / 2)}))", m)


def Tu(pts, r, m): return ("tube([" + ",".join("(" + ",".join(g(c) for c in p) + ")" for p in pts) + f"],r={g(r)})", m)
def Sp(x, y, z, r, m): return (f"sphere({g(r)},segs=24,at=({g(x)},{g(y)},{g(z)}))", m)


def legs(w, d, h, m, t=.045, i=.03): return [B(sx * (w / 2 - i) - t / 2, sx * (w / 2 - i) + t / 2, sy * (d / 2 - i) - t / 2, sy * (d / 2 - i) + t / 2, 0, h, m) for sx in (-1, 1) for sy in (-1, 1)]


def fronts(w, d, z0, z1, n, m, rows=1, handle=None):
    out = []; cw, rh = w / n, (z1 - z0) / rows
    for i in range(n):
        for j in range(rows):
            x0, x1, a, b = -w / 2 + i * cw + .002, -w / 2 + (i + 1) * cw - .002, z0 + j * rh + .002, z0 + (j + 1) * rh - .002; out.append(B(x0, x1, -d / 2, -d / 2 + .018, a, b, m))
            if handle: hx = (x1 - .04 if i % 2 == 0 else x0 + .04); out.append(B(hx - .006, hx + .006, -d / 2 - .02, -d / 2 - .001, max(a, (a + b) / 2 - .1), min(b, (a + b) / 2 + .1), handle))
    return out


def t_box(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, it.get("finish", "white"), it.get("round", .01))]


def t_sofa(w, d, h, it):
    m = it.get("finish", "linen"); a = .2; n = max(1, round((w - 2 * a) / .75)); cw = (w - 2 * a) / n; o = [B(-w / 2 + .02, w / 2 - .02, -d / 2 + .03, d / 2 - .02, .06, .28, m, .03)]
    o += [B(s * (w / 2 - a / 2) - a / 2, s * (w / 2 - a / 2) + a / 2, -d / 2, d / 2, .05, .6, m, .06) for s in (-1, 1)] + [B(-w / 2 + a, w / 2 - a, d / 2 - .2, d / 2, .28, h - .08, m, .05)]
    for i in range(n): x = -w / 2 + a + i * cw; o += [B(x + .004, x + cw - .004, -d / 2, d / 2 - .2, .285, .45, m, .05), B(x + .015, x + cw - .015, d / 2 - .38, d / 2 - .205, .455, h, m, .07)]
    if it.get("cushion", True): o += [(f"box(0.42,0.13,0.42) | bevel(all,0.05,segs=2) | rot(-18,0,8) | move({g(-w / 2 + a + .26)},{g(d / 2 - .47)},0.68)", "accent")]
    return o + [B(sx * (w / 2 - .1) - .025, sx * (w / 2 - .1) + .025, sy * (d / 2 - .1) - .025, sy * (d / 2 - .1) + .025, 0, .07, "walnut") for sx in (-1, 1) for sy in (-1, 1)]


def t_bed(w, d, h, it):
    """size h is the headboard height; the headboard is at the back."""
    m = it.get("finish", "oak"); mt = min(.5, h - .1); o = [B(-w / 2, w / 2, -d / 2, d / 2 - .06, .08, .28, m, .015), B(-w / 2, w / 2, d / 2 - .06, d / 2, 0, h, it.get("headboard", m), .02), B(-w / 2 + .03, w / 2 - .03, -d / 2 + .03, d / 2 - .07, .285, mt, "white", .06)]
    o += [B(-w / 2 + .01, w / 2 - .01, -d / 2 + .015, d / 2 - .75, mt - .12, mt + .035, "linen", .04), B(-w / 2 + .008, w / 2 - .008, -d / 2 + .2, -d / 2 + .75, mt - .1, mt + .05, "greyfabric", .03)]
    n = 2 if w > 1.25 else 1; pw = min(.68, w / n - .1)
    for i in range(n): x = (i - (n - 1) / 2) * w / n; o.append((f"box({g(pw)},0.42,0.15) | bevel(all,0.06,segs=3) | rot(18,0,0) | move({g(x)},{g(d / 2 - .33)},{g(mt + .12)})", "white"))
    return o


def t_loftbed(w, d, h, it):
    m = it.get("finish", "white"); z = h - .35; o = [B(sx * (w / 2 - .035) - .035, sx * (w / 2 - .035) + .035, sy * (d / 2 - .035) - .035, sy * (d / 2 - .035) + .035, 0, h, m) for sx in (-1, 1) for sy in (-1, 1)]
    return o + [B(-w / 2, w / 2, -d / 2, d / 2, z - .2, z - .08, m), B(-w / 2 + .08, w / 2 - .08, -d / 2 + .08, d / 2 - .08, z - .075, z + .07, "linen", .05), B(-w / 2, w / 2, -d / 2, -d / 2 + .03, h - .06, h, m), B(-w / 2, w / 2, d / 2 - .03, d / 2, h - .06, h, m)] + [B(-w / 2 + .1, -w / 2 + .5, -d / 2 - .03, -d / 2 - .002, .25 * k, .25 * k + .03, m) for k in range(1, max(2, int(z / .25)))]


def t_wardrobe(w, d, h, it): m = it.get("finish", "oak"); return [B(-w / 2, w / 2, -d / 2 + .02, d / 2, 0, h, m)] + fronts(w, d, .06, h - .01, it.get("doors", max(1, round(w / .5))), it.get("door_finish", m), 1, it.get("handle", "black"))
def t_cabinet(w, d, h, it): m = it.get("finish", "cream"); return [B(-w / 2, w / 2, -d / 2 + .02, d / 2, 0, h, m)] + fronts(w, d, .005, h - .005, it.get("doors", max(1, round(w / .45))), it.get("door_finish", m), it.get("rows", 1))
def t_shelf(w, d, h, it): m = it.get("finish", "oak"); n = it.get("shelves", max(1, round(h / .35))); return [B(s * (w / 2 - .01) - .01, s * (w / 2 - .01) + .01, -d / 2, d / 2, 0, h, m) for s in (-1, 1)] + [B(-w / 2 + .02, w / 2 - .02, -d / 2, d / 2, (h - .02) * i / n, (h - .02) * i / n + .02, m) for i in range(n + 1)]
def t_table(w, d, h, it): m = it.get("finish", "walnut"); return [B(-w / 2, w / 2, -d / 2, d / 2, h - .035, h, m, .006)] + legs(w, d, h - .036, it.get("legs", m), .05, .06)
def t_desk(w, d, h, it): return t_table(w, d, h, {"finish": "oak", "legs": "black", **it})
def t_coffeetable(w, d, h, it): m = it.get("finish", "walnut"); r = min(w, d) / 2; return [Cy(0, 0, h - .035, h, r, m, segs=48), Cy(0, 0, .02, h - .036, r * .18, m), Cy(0, 0, 0, .02, r * .6, m, segs=48)] if abs(w - d) < .05 else t_table(w, d, h, it)


def t_chair(w, d, h, it):
    m = it.get("finish", "walnut"); return legs(w, d, .43, m, .035, .03) + [B(-w / 2, w / 2, -d / 2, d / 2 - .03, .431, .48, it.get("seat", "linen"), .015), B(-w / 2 + .01, w / 2 - .01, d / 2 - .03, d / 2, .44, h, it.get("seat", "linen"), .012)]


def t_stool(w, d, h, it): m = it.get("finish", "oak"); return [Cy(0, 0, h - .04, h, min(w, d) / 2, m)] + legs(w * .75, d * .75, h - .041, m, .03, .02)


def t_counter(w, d, h, it):
    """Base cabinets with a worktop. Optional: "sink": centre offset along width, "hob": offset, both in metres."""
    m = it.get("finish", "cream"); top = it.get("top", "stone"); o = [B(-w / 2 + .01, w / 2 - .01, -d / 2 + .06, d / 2, 0, .1, "black"), B(-w / 2, w / 2, -d / 2 + .04, d / 2, .1, h - .04, m), B(-w / 2, w / 2, -d / 2, d / 2, h - .04, h, top, .004)]
    o += [(e.replace(f",{g(-d / 2 + .009)},", f",{g(-d / 2 + .029)},"), mm) for e, mm in filter(None, fronts(w, d, .11, h - .05, it.get("doors", max(1, round(w / .5))), it.get("door_finish", m)))]
    if "sink" in it: x = it["sink"]; o += [B(x - .36, x + .36, -d / 2 + .08, d / 2 - .07, h, h + .006, "steel"), B(x - .31, x + .31, -d / 2 + .12, d / 2 - .14, h + .006, h + .009, "black"), Tu([(x, d / 2 - .1, h), (x, d / 2 - .1, h + .32), (x, d / 2 - .15, h + .39), (x, d / 2 - .24, h + .39), (x, d / 2 - .28, h + .3)], .013, "chrome")]
    if "hob" in it: x = it["hob"]; o += [B(x - .37, x + .37, -d / 2 + .08, d / 2 - .1, h, h + .05, "black", .006)] + [Cy(x + s * .19, 0, h + .05, h + .07, .1, "grey") for s in (-1, 1)]
    return o


def t_island(w, d, h, it): return [B(-w / 2 + .02, w / 2 - .02, -d / 2 + .02, d / 2 - .02, 0, h - .04, it.get("finish", "cream"), .02), B(-w / 2, w / 2, -d / 2, d / 2, h - .04, h, it.get("top", "stone"), .006)]
def t_fridge(w, d, h, it): m = it.get("finish", "steel"); o = [B(-w / 2, w / 2, -d / 2 + .06, d / 2, .02, h, m, .01)]; n = 2 if w > .78 else 1; return o + [B(-w / 2 + i * w / n + .003, -w / 2 + (i + 1) * w / n - .003, -d / 2 + .012, -d / 2 + .055, .05, h - .005, m, .008) for i in range(n)] + [B((-.03 if n == 2 else w / 2 - .06), (-.015 if n == 2 else w / 2 - .045), -d / 2 - .02, -d / 2 + .011, h * .45, h * .75, "chrome")]
def t_hood(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, it.get("finish", "black"), .008), B(-.14, .14, -.03, .0, -.004, -.001, "glow")]
def t_tv(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, "black", .004), B(-w / 2 + .008, w / 2 - .008, -d / 2 - .002, -d / 2 - .0005, .008, h - .008, "screen")]
def t_toilet(w, d, h, it): return [B(-w / 2, w / 2, d / 2 - .18, d / 2, .38, h, "ceramic", .03), (f"cyl({g(w / 2)},0.36,segs=32) | scale(1,{g((d - .16) / w)},1) | move(0,{g(-.08)},0.18)", "ceramic"), (f"cyl({g(w / 2)},0.03,segs=32) | scale(1,{g((d - .16) / w)},1) | move(0,{g(-.08)},0.38)", "white")]
def t_basin(w, d, h, it): m = it.get("finish", "oak"); return [B(-w / 2, w / 2, -d / 2, d / 2, .25, h - .03, m, .006), B(-w / 2, w / 2, -d / 2, d / 2, h - .03, h, "stone"), (f"cone({g(min(w, d) * .28)},{g(min(w, d) * .4)},0.12,segs=36) | move(0,-0.02,{g(h + .06)})", "ceramic"), Tu([(0, d / 2 - .05, h), (0, d / 2 - .05, h + .22), (0, d / 2 - .09, h + .26), (0, d / 2 - .17, h + .25)], .011, "chrome")]
def t_shower(w, d, h, it): o = [Tu([(0, d / 2 - .03, 1.0), (0, d / 2 - .03, h - .05), (0, d / 2 - .1, h), (0, d / 2 - .35, h)], .01, "chrome"), Cy(0, d / 2 - .35, h - .035, h - .015, .11, "chrome"), B(-.1, .1, d / 2 - .05, d / 2 - .005, 1.0, 1.05, "chrome")]; return o + ([B(-w / 2, w / 2, -d / 2, -d / 2 + .01, 0, 2, "glass")] if it.get("screen", True) else [])
def t_mirror(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, it.get("finish", "oak"), .004), B(-w / 2 + .015, w / 2 - .015, -d / 2 - .003, -d / 2 - .001, .015, h - .015, "mirror")]
def t_washer(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, "white", .015), (f"cyl(0.18,0.02,segs=36,axis=y,at=(0,{g(-d / 2 - .012)},{g(h * .47)}))", "grey"), (f"cyl(0.14,0.02,segs=36,axis=y,at=(0,{g(-d / 2 - .02)},{g(h * .47)}))", "screen")]
def t_rug(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, .001, max(.008, h), it.get("finish", "rug"))]


def t_curtain(w, d, h, it):
    n = max(6, round(w / .05)); xs = [(-w / 2 + w * i / n, d * .3 * (1 if i % 2 else -1)) for i in range(n + 1)]
    row = lambda z: "[" + ",".join(f"({g(x)},{g(y)},{g(z)})" for x, y in xs) + "]"
    return [(f"sheet([{row(.02)},{row(h)}],t=0.006)", it.get("finish", "linen"))]


def t_plant(w, d, h, it):
    r = min(w, d) / 2; o = [Cy(0, 0, 0, h * .25, r * .5, "ceramic", r * .65), Tu([(0, 0, h * .2), (r * .08, 0, h * .5), (0, r * .05, h * .72)], .012, "walnut")]
    for i in range(14): a = i * 2.4; q = r * (.25 + .6 * ((i * 7) % 10) / 10); o.append((f"ellipsoid({g(r * .34)},{g(r * .16)},{g(r * .05)}) | rot(0,{g(-25 + (i * 37) % 50)},{g(math.degrees(a))}) | move({g(q * math.cos(a) * .8)},{g(q * math.sin(a) * .8)},{g(h * (.55 + .42 * i / 14))})", "leaf"))
    return o


def t_tank(w, d, h, it): r = min(w, d) / 2; return [Cy(0, 0, 0, h * .85, r, it.get("finish", "grey"), segs=40), Cy(0, 0, h * .85, h, r, it.get("finish", "grey"), r * .35, segs=40)]
def t_car(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, .25, h * .58, it.get("finish", "grey"), .12), B(-w / 2 + .1, w / 2 - .1, -d / 2 + d * .24, d / 2 - d * .12, h * .58, h, "screen", .18)] + [(f"cyl(0.32,0.2,segs=28,axis=x,at=({g(sx * (w / 2 - .11))},{g(sy * d * .31)},0.32))", "black") for sx in (-1, 1) for sy in (-1, 1)]


def t_picture(w, d, h, it): return [B(-w / 2, w / 2, -d / 2, d / 2, 0, h, it.get("finish", "oak")), B(-w / 2 + .02, w / 2 - .02, -d / 2 - .002, -d / 2 - .0005, .02, h - .02, "white"), (f"cyl({g(min(w, h) * .2)},0.002,segs=40,axis=y,at=(0,{g(-d / 2 - .004)},{g(h * .6)}))", "accent"), B(-w / 2 + .06, w / 2 - .06, -d / 2 - .006, -d / 2 - .0035, .06, h * .35, "leaf")]


def make(it): return globals().get("t_" + it["type"], t_box)(*it["size"][:3], it)


def ceiling(p):
    """Origin is the ceiling; everything hangs down. "drop" lowers a fan or pendant."""
    k = p["kind"]; s = p.get("size", 1.2 if k == "fan" else .5 if k == "fanlight" else .42); dr = p.get("drop", .3 if k != "lamp" else 0); o = []
    if k == "lamp" and not dr: return [Cy(0, 0, -.07, -.001, s / 2, p.get("finish", "oak"), segs=44), Cy(0, 0, -.085, -.071, s / 2 - .012, "glow", segs=44)]
    if k == "lamp": return [Cy(0, 0, -dr + .1, -.001, .004, "black", segs=8), (f"cone({g(s / 2)},{g(s / 5)},{g(s * .45)},segs=40,at=(0,0,{g(-dr)}))", p.get("finish", "linen")), Sp(0, 0, -dr - s * .17, s * .16, "glow")]
    o = [Cy(0, 0, -.06, -.001, .065, "white"), Cy(0, 0, -dr + .05, -.06, .012, "white", segs=12), Cy(0, 0, -dr - .06, -dr + .06, .1, "white")]
    n = p.get("blades", 3); R = s / 2
    o += [(f"box({g(R - .09)},0.13,0.008,at=({g((R + .09) / 2)},0,0)) | rot(8,0,0) | rot(0,0,{g(360 * i / n + 20)}) | move(0,0,{g(-dr)})", p.get("blade_finish", "oak")) for i in range(n)]
    if k == "fanlight" or p.get("light"): o.append(Cy(0, 0, -dr - .1, -dr - .061, .12 if s > .8 else s * .32, "glow"))
    return o


def wall_point(p):
    """Origin on the wall face, front towards -Y."""
    k = p["kind"]
    if k == "aircon": w = p.get("size", .8); return [B(-w / 2, w / 2, -.22, -.002, -.15, .15, "white", .04), B(-w / 2 + .05, w / 2 - .05, -.2, -.1, -.157, -.151, "grey")]
    if k == "wallfan": return [B(-.05, .05, -.08, -.002, -.16, .02, "white", .01), ("cyl(0.05,0.14,segs=24,axis=y,at=(0,-0.17,0))", "white"), ("torus(0.21,0.008,segs=40) | rot(90,0,0) | move(0,-0.25,0)", "white")] + [(f"box(0.16,0.006,0.09,at=(0.1,0,0)) | rot(0,{g(120 * i)},0) | move(0,-0.25,0)", "glass") for i in range(3)]
    if k == "walllamp": return [Cy(0, -.06, -.1, .1, .04, "glow"), B(-.02, .02, -.04, -.001, -.03, .03, "black")]
    if k == "heater": return [B(-.11, .11, -.08, -.001, -.18, .18, "white", .02)]
    if k in ("db", "meter"): return [B(-.15, .15, -.07, -.001, -.19, .19, "white" if k == "db" else "grey", .01), B(-.12, .12, -.075, -.071, -.08, .08, "screen")]
    if k == "water": return [("cyl(0.012,0.06,segs=16,axis=y,at=(0,-0.031,0))", "chrome")]
    w = .146 if k == "socket2" else .086; o = [B(-w / 2, w / 2, -.01, -.0005, -.043, .043, "plate", .003)]
    if k == "switch":
        n = p.get("gang", 1); return o + [B((i - (n - 1) / 2) * .024 - .01, (i - (n - 1) / 2) * .024 + .01, -.014, -.0105, -.018, .018, "white") for i in range(n)]
    return o + [B(x - .004, x + .004, -.0115, -.0102, z - .007, z + .007, "black") for c in ((-.036, .036) if k == "socket2" else (0,)) for x, z in ((c, .014), (c - .012, -.01), (c + .012, -.01))]


def opening(o, t):
    """Frames, glass and door leaves. x runs along the wall from its start, y across its thickness."""
    a, b, s, h, k = o["at"], o["at"] + o["w"], o["sill"], o["head"], o["kind"]; fr = o.get("frame", "black" if k != "door" else "white"); e = .04; y = t / 2 + .004; out = []
    if k == "gap": return out
    out += [B(a, a + e, -y, y, s, h, fr), B(b - e, b, -y, y, s, h, fr), B(a + e, b - e, -y, y, h - e, h, fr)]
    if k == "window":
        out.append(B(a + e, b - e, -y, y, s, s + e, fr)); n = max(1, round((b - a - 2 * e) / .7)); w = (b - a - 2 * e) / n
        for i in range(n):
            x0 = a + e + i * w; out.append(B(x0 + .002, x0 + w - .002, -.004, .004, s + e, h - e, "glass"))
            if i: out.append(B(x0 - .015, x0 + .015, -.02, .02, s + e, h - e, fr))
        for i in range(o.get("bars", 0)): x = a + e + (b - a - 2 * e) * (i + 1) / (o["bars"] + 1); out.append(B(x - .012, x + .012, -.045, -.021, s + e, h - e, o.get("bar_finish", "oak")))
    if k == "slide":
        m = (a + b) / 2
        for x0, x1, yy in ((a + e, m + .03, .018), ((m - .03, b - e, -.018) if not o.get("open") else (a + e + .03, m + .06, -.018))):
            out += [B(x0, x0 + .045, yy - .014, yy + .014, s, h - e, fr), B(x1 - .045, x1, yy - .014, yy + .014, s, h - e, fr), B(x0 + .045, x1 - .045, yy - .014, yy + .014, s, s + .07, fr), B(x0 + .045, x1 - .045, yy - .014, yy + .014, h - e - .05, h - e, fr), B(x0 + .045, x1 - .045, yy - .003, yy + .003, s + .07, h - e - .05, "glass")]
    if k == "door":
        L = b - a - 2 * e - .006; st = o.get("hinge", "start") == "start"; hx = a + e + .003 if st else b - e - .003; sd = -1 if o.get("swing", "left") == "right" else 1; ang = o.get("open", 80) * sd * (1 if st else -1); dx = L / 2 if st else -L / 2
        mv = f" | rot(0,0,{g(ang)}) | move({g(hx)},{g(sd * (y - .02))},0)"
        out += [(f"box({g(L)},0.038,{g(h - e - .012)},at=({g(dx)},0,{g((h - e - .012) / 2 + .006)}))" + mv, o.get("finish", "oak")), (f"box(0.12,0.1,0.016,at=({g(2 * dx - math.copysign(.09, dx))},0,1.0))" + mv, "black")]
    return out
