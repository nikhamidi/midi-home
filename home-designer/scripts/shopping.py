#!/usr/bin/env python3
"""Lamp, fan and furniture list as CSV, with a suggested lamp output per room.
Usage: shopping.py house.json [-o shopping.csv]
Suggested lumens = floor area x target lux / 0.55 (light lost to walls, height and dust)."""
import argparse, csv
from house import *

LUX = {"living": 120, "bed": 100, "master": 100, "kitchen": 180, "dining": 120, "bath": 150, "office": 180, "study": 180, "hall": 70}   # general light; add a task lamp at desks and worktops


def rows(h):
    out = []
    for r in h["rooms"]:
        ps = [p for p in h["points"] if p["room"] == r["id"]]; lamps = [p for p in ps if p["kind"] in ("lamp", "fanlight", "walllamp") or p.get("light")]; key = (r["id"] + r["name"]).lower()
        if lamps and not r.get("outdoor"):
            lux = r.get("lux") or next((v for k, v in LUX.items() if k in key), 120); hi = 1 + max(0, r["ceiling"] - 2.7) * .25; lm = r["shape"].area * lux / .55 * hi / len(lamps); wet = "bath" in key
            k = r.get("kelvin", 4000 if any(s in key for s in ("kitchen", "bath", "office", "study")) else 3000); out.append([r["name"], "Fan with light" if lamps[0]["kind"] == "fanlight" else "Lamp", len(lamps), f"about {round(lm, -2):.0f} lm each (roughly {max(6, round(lm / 95)):.0f} W LED)", f"{k}K" + (", moisture rated" if wet else ""), ""])
        elif lamps: out.append([r["name"], "Outdoor lamp", len(lamps), "1000 to 1600 lm", "3000K, IP54 if covered, IP65 if exposed", ""])
        for p in ps:
            if p["kind"] == "fan": out.append([r["name"], "Ceiling fan", 1, f"{p.get('size', 1.2) / .0254:.0f} in", f"drop {fmt(h, p.get('drop', .3))}" + (", with light" if p.get("light") else ""), ""])
            if p["kind"] == "wallfan": out.append([r["name"], "Wall fan", 1, f"{p.get('size', .4) / .0254:.0f} in", "", ""])
    for it in h["items"]:
        if it.get("buy", True) and it["type"] not in ("box",): r = room(h, it["room"]); out.append([r["name"] if r else "", it.get("label", it["type"]), 1, " x ".join(f"{v * 100:.0f}" for v in it["size"][:3]) + " cm (W x D x H)", it.get("finish", ""), it.get("price", "")])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("house"); ap.add_argument("-o", "--out", default="shopping.csv"); a = ap.parse_args(); R = rows(load(a.house))
    with open(a.out, "w", newline="", encoding="utf-8-sig") as fh: w = csv.writer(fh); w.writerow(["Room", "Item", "Qty", "Size / output", "Notes", "Budget each", "Shop", "Price paid", "Bought"]); w.writerows(r + ["", "", ""] for r in R)
    print(f"{a.out}: {len(R)} lines")
