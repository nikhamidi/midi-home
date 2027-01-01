#!/usr/bin/env python3
"""Electrician's PDF: marked plan, every wall that has a point (seen from inside, with a
small key plan top right), then the schedule. Usage: electrical_pdf.py house.json [-o file.pdf]"""
import argparse, collections
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor as C, white
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle as PS
from house import *

INK, GR, OLD, LOOP, DB = C("#2a2826"), C("#6b655d"), C("#3d6f8e"), C("#c9620f"), C("#b3261e"); mm = 72 / 25.4; PW, PH = A4
SYM = {"socket": "S", "socket2": "S2", "switch": "W", "lamp": "L", "fan": "F", "fanlight": "FL", "wallfan": "F", "aircon": "A", "heater": "H", "data": "T", "db": "DB", "meter": "M", "water": "WP", "walllamp": "L"}
NAME = {"socket": "Socket", "socket2": "Double socket", "switch": "Switch", "lamp": "Lamp", "fan": "Ceiling fan", "fanlight": "Fan with light", "wallfan": "Wall fan", "aircon": "Aircon point", "heater": "Water heater point", "data": "Data / TV / fibre", "db": "DB box", "meter": "Meter", "water": "Water point", "walllamp": "Wall lamp"}


def colour(p): return OLD if p["status"] == "existing" else DB if p["feed"].upper() == "DB" else LOOP
def label(p): return SYM.get(p["kind"], "?") if p["status"] == "existing" else str(p["id"])


class Doc:
    def __init__(s, h, out):
        s.h = h; s.c = canvas.Canvas(out, pagesize=A4); s.c.setTitle(f"Electrical points - {h['name']}"); s.c.setAuthor(""); s.pg = 0; s.new_ids = {id(p) for p in h["points"] if p["status"] != "existing"}

    def head(s, title, sub):
        s.pg += 1; c = s.c; c.setFillColor(INK); c.setFont("Helvetica-Bold", 16); c.drawString(15 * mm, PH - 17 * mm, title); c.setFillColor(GR); c.setFont("Helvetica", 9.5); c.drawString(15 * mm, PH - 22.5 * mm, sub); c.drawRightString(PW - 15 * mm, 9 * mm, f"Page {s.pg}")

    def plan(s, ox, oy, S, mini=None):
        """Draw the floor plan. mini = (a, b) highlights one wall for the key plan."""
        c, h = s.c, s.h; x0, y0, _, _ = bounds(h); X = lambda x: ox + (x - x0) * S; Y = lambda y: oy - (y - y0) * S

        def poly(pts, fill=None, stroke=None, w=.4):
            p = c.beginPath(); p.moveTo(X(pts[0][0]), Y(pts[0][1])); [p.lineTo(X(a), Y(b)) for a, b in pts[1:]]; p.close()
            if fill: c.setFillColor(fill)
            if stroke: c.setStrokeColor(stroke); c.setLineWidth(w)
            c.drawPath(p, fill=1 if fill else 0, stroke=1 if stroke else 0)
        for r in h["rooms"]:
            if r.get("outdoor"): poly(r["poly"], C("#f1eee8"))
        if not mini:
            for it in h["items"]:
                if it["type"] not in ("rug", "picture", "curtain"): poly(list(it["shape"].exterior.coords)[:-1], C("#f4f1eb"), C("#cfc8bc"))
        for w in h["walls"]:
            u = ((w["b"][0] - w["a"][0]) / w["len"], (w["b"][1] - w["a"][1]) / w["len"]); n = (-u[1], u[0]); e = w["t"] / 2
            q = lambda s0, s1: [(w["a"][0] + u[0] * a + n[0] * b, w["a"][1] + u[1] * a + n[1] * b) for a, b in ((s0, -e), (s1, -e), (s1, e), (s0, e))]
            pos = -e
            for o in sorted(w["openings"], key=lambda o: o["at"]):
                if o["at"] > pos: poly(q(pos, o["at"]), C("#5a544c"))
                pos = o["at"] + o["w"]
                if o["kind"] in ("window", "slide"): poly(q(o["at"], pos), C("#dbe8ee"), C("#5a544c"))
                sw = door_swing(w, o)
                if sw and not mini: c.setStrokeColor(C("#a89f92")); c.setLineWidth(.7); c.line(X(sw[1][0]), Y(sw[1][1]), X(sw[2][0]), Y(sw[2][1]))
            if pos < w["len"] + e: poly(q(pos, w["len"] + e), C("#5a544c"))
        if mini: c.setStrokeColor(DB); c.setLineWidth(3); c.line(X(mini[0][0]), Y(mini[0][1]), X(mini[1][0]), Y(mini[1][1]))
        return X, Y

    def sym(s, x, y, p, r=1.9 * mm):
        c = s.c; t = label(p); c.setFillColor(colour(p)); c.setStrokeColor(white); c.setLineWidth(.7); (c.roundRect(x - r, y - r, 2 * r, 2 * r, 1.2, 1, 1) if p["status"] == "existing" else c.circle(x, y, r, 1, 1)); c.setFillColor(white); fs = 7.2 if len(t) < 2 else 6.2; c.setFont("Helvetica-Bold", fs); c.drawCentredString(x, y - fs * .36, t)

    def page_plan(s):
        h, c = s.h, s.c; s.head("Electrical points: marked plan", f"{h['name']}. Sketch for quotation: confirm every position on site."); x0, y0, x1, y1 = bounds(h); S = min(118 * mm / (x1 - x0), 228 * mm / (y1 - y0)); X, Y = s.plan(17 * mm, PH - 41 * mm, S)
        c.setFillColor(C("#8d8577")); c.setFont("Helvetica-Bold", 8)
        for r in h["rooms"]:                                  # put each name where it does not cover a symbol
            t = r["name"].upper(); x0_, y0_, x1_, y1_ = r["shape"].bounds; hw = c.stringWidth(t, "Helvetica-Bold", 8) / 2 / S; sp = []
            for i in range(1, 12):
                for j in range(1, 24):
                    q = Point(x0_ + (x1_ - x0_) * i / 12, y0_ + (y1_ - y0_) * j / 24); ln = LineString([(q.x - hw, q.y), (q.x + hw, q.y)])
                    if r["shape"].contains(ln) or i == 6: sp.append((min([.5] + [ln.distance(Point(p["at"])) for p in h["points"]]) - (0 if r["shape"].contains(ln) else 9) - .05 * q.distance(r["shape"].centroid), q))
            q = max(sp, key=lambda k: k[0])[1]; c.drawCentredString(X(q.x), Y(q.y) - 3, t)
        placed = []
        for p in h["points"]:                                 # nudge wall points into their room, then apart
            x, y = p["at"]; r = room(h, p["room"]); u = (1, 0)
            if r and p["kind"] in WALL_KINDS: a, b, u, n, L = min(edges(r), key=lambda e: LineString([e[0], e[1]]).distance(Point(x, y))); k = 2.9 * mm / S; x += n[0] * k; y += n[1] * k
            px, py = X(x), Y(y); step = 0
            while any(math.hypot(px - a, py - b) < 4.1 * mm for a, b in placed) and step < 40: step += 1; d = (step + 1) // 2 * 1.1 * mm * (1 if step % 2 else -1); px, py = X(x) + u[0] * d, Y(y) - u[1] * d
            placed.append((px, py)); s.sym(px, py, p)
        kx = X(x1) + 9 * mm; ky = PH - 41 * mm; c.setFillColor(INK); c.setFont("Helvetica-Bold", 10.5); c.drawString(kx, ky, "Key"); ky -= 7 * mm

        def key(col, t, txt, round_):
            nonlocal ky
            r = 1.9 * mm; c.setFillColor(col); (c.circle(kx + r, ky + 1 * mm, r, 0, 1) if round_ else c.roundRect(kx, ky - .9 * mm, 2 * r, 2 * r, 1.2, 0, 1)); c.setFillColor(white); c.setFont("Helvetica-Bold", 6.4); c.drawCentredString(kx + r, ky + .2 * mm, t); c.setFillColor(INK); c.setFont("Helvetica", 9); c.drawString(kx + 6 * mm, ky, txt); ky -= 5.6 * mm
        new = [p for p in h["points"] if p["status"] != "existing"]; nd = sum(p["feed"].upper() == "DB" for p in new)
        if nd: key(DB, "1", f"New, direct from DB ({nd})", True)
        if len(new) - nd: key(LOOP, "2", f"New, looped ({len(new) - nd})", True)
        for k in dict.fromkeys(p["kind"] for p in h["points"] if p["status"] == "existing"): key(OLD, SYM[k], NAME[k] + ", existing", False)
        ky -= 3 * mm; c.setFillColor(INK); c.setFont("Helvetica-Bold", 10.5); c.drawString(kx, ky, "New points by room"); ky -= 5.5 * mm
        for r in h["rooms"]:
            ids = ", ".join(str(p["id"]) for p in new if p["room"] == r["id"])
            if ids: c.setFont("Helvetica", 9); c.drawString(kx, ky, r["name"][:20]); c.setFont("Helvetica-Bold", 9); c.drawRightString(PW - 13 * mm, ky, ids); ky -= 5 * mm
        c.showPage()

    def walls(s):
        h, c = s.h, s.c
        for r in h["rooms"]:
            views = []
            for i, (a, b, u, n, L) in enumerate(edges(r)):
                ps = []
                for p in h["points"]:
                    if p["room"] != r["id"] or p["kind"] not in WALL_KINDS: continue
                    if min(range(len(edges(r))), key=lambda j: LineString(edges(r)[j][:2]).distance(Point(p["at"]))) == i: ps.append((along(a, u, n, *p["at"])[0], p))
                if ps: views.append((a, b, u, n, L, ps))
            for k, v in enumerate(views):
                if k % 2 == 0:
                    if k: c.showPage()
                    s.head(r["name"], "Each wall is drawn as you see it standing in the room. Heights are from finished floor, distances from the wall corner.")
                s.elevation(r, v, PH - 32 * mm - (k % 2) * 124 * mm)
            if views: c.showPage()

    def elevation(s, r, v, top):
        h, c = s.h, s.c; a, b, u, n, L, ps = v; H = r["ceiling"]; il, ir = insets(h, r, a, b); bx0, by0, bx1, by1 = bounds(h); k = min(30 * mm / (bx1 - bx0), 34 * mm / (by1 - by0)); mw, mh = (bx1 - bx0) * k, (by1 - by0) * k; mx = PW - 17 * mm - mw
        c.setStrokeColor(C("#cfc8bc")); c.setLineWidth(.6); c.rect(mx - 2 * mm, top - mh - 2 * mm, mw + 4 * mm, mh + 4 * mm); s.plan(mx, top, k, (a, b))
        d = {(0, -1): "top of plan", (0, 1): "bottom of plan", (-1, 0): "left of plan", (1, 0): "right of plan"}.get((round(-n[0]), round(-n[1])), "angled")
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 11.5); c.drawString(15 * mm, top - 4 * mm, f"Wall at the {d}"); c.setFont("Helvetica", 9); c.setFillColor(GR); c.drawString(15 * mm, top - 9 * mm, f"{fmt(h, L - il - ir)} long between wall faces, ceiling {fmt(h, H)}. Shown in red on the small plan.")
        S = min(112 * mm / L, 72 * mm / H); ox = 24 * mm - il * S; oy = top - 18 * mm - H * S; X = lambda q: ox + q * S; Y = lambda z: oy + z * S
        c.setFillColor(C("#fbfaf7")); c.setStrokeColor(INK); c.setLineWidth(1); c.rect(X(il), Y(0), (L - il - ir) * S, H * S, 1, 1)
        for kind, o0, o1, z0, z1, w, o in openings_on(h, a, u, n, L):
            o0, o1 = max(o0, il), min(o1, L - ir)
            if o1 - o0 < .12: continue
            c.setFillColor(C("#dbe8ee") if kind in ("window", "slide") else C("#e9e4da")); c.setStrokeColor(C("#8d8577")); c.setLineWidth(.6); c.rect(X(o0), Y(z0), (o1 - o0) * S, (z1 - z0) * S, 1, 1); c.setFillColor(GR); c.setFont("Helvetica", 7.5); c.drawCentredString(X((o0 + o1) / 2), Y((z0 + z1) / 2), {"slide": "sliding door", "gap": "opening"}.get(kind, kind))
        for it in h["items"]:
            if it["type"] in ("rug", "curtain") or it["room"] != r["id"]: continue
            q = [along(a, u, n, x, y) for x, y in it["shape"].exterior.coords]
            if min(t[1] for t in q) > .45: continue
            i0, i1 = max(il, min(t[0] for t in q)), min(L - ir, max(t[0] for t in q)); z0, z1 = it["z"], min(H, it["z"] + it["size"][2])
            if i1 - i0 < .03: continue
            c.setFillColor(C("#f1ece2")); c.setStrokeColor(C("#b9b0a1")); c.setLineWidth(.5); c.setDash(2, 1.5); c.rect(X(i0), Y(z0), (i1 - i0) * S, (z1 - z0) * S, 1, 1); c.setDash(); c.setFillColor(C("#8d8577")); c.setFont("Helvetica", 7)
            if (i1 - i0) * S > 30: c.drawCentredString(X((i0 + i1) / 2), Y(z1) - 8, it.get("label", it["type"]))
        done = []
        for t, p in sorted(ps, key=lambda q: q[0]):
            x, y = X(min(max(t, 0), L)), Y(p["z"])
            while any(abs(x - q[0]) < 4 * mm and abs(y - q[1]) < 4 * mm for q in done): x += 4.1 * mm
            done.append((x, y)); s.sym(x, y, p, 2 * mm)
            if p["status"] != "existing": c.setStrokeColor(colour(p)); c.setLineWidth(.5); c.setDash(1.5, 1.5); c.line(x, y - 2 * mm, x, Y(0)); c.setDash()
        ly = Y(0) - 5 * mm; c.setFont("Helvetica", 8.5); c.setFillColor(INK)
        col = 0; names = ("left", "right")
        for t, p in sorted(ps, key=lambda q: q[0]):
            side, m = (0, t - il) if t <= L / 2 else (1, L - ir - t); nm = NAME[p["kind"]]; txt = f"{label(p)}  {nm}" + (f" for {p['for']}" if p["for"] and p["for"].lower() not in nm.lower() else "") + f": {fmt(h, max(0, m))} from {names[side]}, {fmt(h, p['z'])} high"
            fs = 8.5
            while c.stringWidth(txt, "Helvetica", fs) > 88 * mm and fs > 6: fs -= .25
            c.setFont("Helvetica", fs); c.setFillColor(colour(p)); c.drawString(24 * mm + 90 * mm * (col % 2), ly - (col // 2) * 4.4 * mm, txt); col += 1

    def schedule(s):
        h, c = s.h, s.c; st = PS("a", fontName="Helvetica", fontSize=9, leading=11.2, textColor=INK); sb = PS("b", parent=st, fontName="Helvetica-Bold"); hd = PS("h", parent=sb, textColor=white); P = Paragraph
        rows = [[P(t, hd) for t in ("No.", "Point", "Room", "For", "Height", "Power from")]]; sty = [("BACKGROUND", (0, 0), (-1, 0), C("#4a453e")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 1), (-1, -1), .4, C("#d8d2c7")), ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]
        new = [p for p in h["points"] if p["status"] != "existing"]
        from xml.sax.saxutils import escape as E
        for r in h["rooms"]:
            for p in new:
                if p["room"] != r["id"]: continue
                db = p["feed"].upper() == "DB"; rows.append([P(f'<font color="{"#b3261e" if db else "#c9620f"}">{E(str(p["id"]))}</font>', sb), P(NAME[p["kind"]], st), P(E(r["name"]), st), P(E(p["for"] or "-"), st), P(fmt(h, p["z"]), st), P("Direct from DB" if db else E("Loop: " + p["feed"] if p["feed"] and p["feed"] != "loop" else "Looped"), st)])
        if len(rows) > 1:
            T = Table(rows, colWidths=[x * mm for x in (12, 32, 36, 46, 20, 34)], repeatRows=1); T.setStyle(TableStyle(sty)); parts = T.split(180 * mm, 240 * mm)
            for q in parts: s.head("New points schedule", "Heights are from finished floor and are proposals. Owner to confirm on site before cutting."); w, hh = q.wrap(180 * mm, 240 * mm); q.drawOn(c, 15 * mm, PH - 28 * mm - hh); c.showPage()
        ex = collections.Counter((p["kind"], room(h, p["room"])["name"] if p["room"] else "-") for p in h["points"] if p["status"] == "existing"); by = collections.OrderedDict()
        for (k, rn), q in ex.items(): by.setdefault(k, []).append(f"{rn}{f' x{q}' if q > 1 else ''}")
        s.head("Check before quoting", "For the electrician to confirm with the owner."); y = PH - 32 * mm

        def para(t, style=st, gap=2.5):
            nonlocal y
            p = P(t, style); w, hh = p.wrap(180 * mm, 200 * mm); p.drawOn(c, 15 * mm, y - hh); y -= hh + gap * mm
        nd = sum(p["feed"].upper() == "DB" for p in new)
        for t in ["<b>Total load</b> against the incoming supply and main switch, with aircons, water heaters, oven and hob included.", f"<b>Free ways in the DB box</b> for {nd} new direct circuit(s), each with its own breaker.", "<b>RCD / RCCB protection</b> and earthing, especially for bathrooms, kitchen and outdoor points.", "<b>Looped sockets:</b> confirm no heavy appliance (aircon, heater, oven, hob) ends up on a loop.", "<b>Outdoor points</b> need weatherproof covers.", "All work by a licensed electrician, to local rules. This document is a layout sketch, not an electrical design."]: para("•  " + t)
        if by:
            y -= 3 * mm; para("<b>Existing points</b>")
            for k, l in by.items(): para(f"{NAME[k]}: {E(', '.join(l))}", st, 1.2)
        c.showPage(); c.save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("house"); ap.add_argument("-o", "--out", default="electrical-points.pdf"); a = ap.parse_args(); h = load(a.house)
    if not h["points"]: raise SystemExit("no points in house.json")
    d = Doc(h, a.out); d.page_plan(); d.walls(); d.schedule(); print(f"{a.out}: {d.pg} pages")
