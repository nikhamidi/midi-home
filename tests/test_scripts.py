"""Run with: python tests/test_scripts.py      (add --build to also build the 3D model; needs Node)"""
import copy, json, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); S = os.path.join(ROOT, "home-designer", "scripts"); sys.path.insert(0, S)
import check, house, furniture
SAMPLE = json.load(open(os.path.join(ROOT, "examples", "sample-terrace", "house.json"), encoding="utf-8")); STARTER = json.load(open(os.path.join(ROOT, "home-designer", "assets", "starter.json"), encoding="utf-8"))


def messages(h):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(h, f)
    r = check.run(house.load(f.name)); os.unlink(f.name); return r


def changed(**kw):
    h = copy.deepcopy(SAMPLE)
    for path, v in kw.items():
        kind, name, key = path.split("__"); next(x for x in h[kind] if str(x["id"]) == name.replace("_", " "))[key] = v
    return h


def expect(title, h, word, level="ERROR"):
    hit = [m for k, m in messages(h) if k == level and word in m]; assert hit, f"{title}: expected {level} containing '{word}', got {messages(h)}"; print("ok  ", title)


if __name__ == "__main__":
    for n, h in (("sample", SAMPLE), ("starter", STARTER)): assert not messages(h), (n, messages(h)); print("ok  ", n, "house is clean")
    expect("furniture in a wall", changed(items__master_wardrobe__at=[1.0, 8.3]), "goes into wall")
    expect("furniture overlap", changed(items__coffee_table__at=[5.0, 10.1]), "overlap")
    expect("blocked door", changed(items__bookshelf__at=[2.65, 2.2]), "blocks the door")
    expect("door hits furniture", changed(items__wardrobe_2__at=[1.68, 5.84]), "when it opens")
    expect("switch behind wardrobe", changed(points__W4__at=[1.0, 8.27]), "hidden behind")
    expect("socket behind sofa", changed(points__5__at=[5.925, 10.1]), "hidden behind", "WARN")
    expect("low fan", changed(points__F1__drop=.9, points__F1__blade_z=1.9), "blades at")
    expect("fan near wall", changed(points__F2__size=2.6), "from a wall", "WARN")
    expect("item above ceiling", changed(items__bookshelf__size=[1.0, .3, 3.0]), "taller than the ceiling")
    expect("window past the wall", changed(walls__front__openings=[{"kind": "window", "at": 5.5, "w": 1.5}]), "past the end")
    dark = copy.deepcopy(SAMPLE); dark["points"] = [p for p in dark["points"] if p["id"] != "L1"]; expect("room without a lamp", dark, "no lamp point", "WARN")
    shared = copy.deepcopy(SAMPLE); w = next(x for x in shared["walls"] if x["id"] == "spine"); L = house.edges({"shape": house.sbox(2.9, 6.5, 6, 12)}); left = next(e for e in L if e[3][0] > .9)
    assert left[0][1] > left[1][1], "looking at the left wall from inside, 'left' must be the bottom of the plan"; print("ok   elevations are not mirrored")
    with tempfile.TemporaryDirectory() as d:
        odd = {"name": "Odd <house> & co", "units": "ft", "rooms": [{"id": "l", "name": "L room", "poly": [[0, 0], [6, 0], [6, 3], [3, 3], [3, 5], [0, 5]], "floor": "tile"}, {"id": "s", "name": "Slanted", "poly": [[6, 0], [9, 0], [8, 3], [6, 3]]}],
               "walls": [{"a": a, "b": b} for a, b in zip([[0, 0], [9, 0], [8, 3], [3, 3], [3, 5], [0, 5], [6, 0]], [[9, 0], [8, 3], [3, 3], [3, 5], [0, 5], [0, 0], [6, 3]])], "roof": {"type": "flat"}, "finishes": {"wall": "#eef0ea", "sage": {"like": "cream", "color": "#8b9a80"}},
               "items": [{"type": t[2:], "at": [1 + i % 5, 1 + i % 2], "size": [.9, .6, 1.2], "rot": 37 * i, "finish": "sage" if i % 3 == 0 else "oak"} for i, t in enumerate(k for k in dir(furniture) if k.startswith("t_"))] + [{"type": "spaceship", "at": [1, 4], "size": [1, 1, 1]}],
               "points": [{"kind": k, "at": [0.05, .5 + i * .3], "feed": "DB" if i % 2 else "loop", "for": "a & b"} for i, k in enumerate(sorted(check.WALL_KINDS))] + [{"kind": k, "at": [1.5, 2]} for k in check.CEIL_KINDS]}
        p = os.path.join(d, "odd.json"); json.dump(odd, open(p, "w")); run = lambda s, *a: subprocess.run([sys.executable, os.path.join(S, s), p, *a], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
        run("electrical_pdf.py", "-o", d + "/e.pdf"); run("shopping.py", "-o", d + "/s.csv"); run("build.py", "-o", d, "--source-only"); print("ok   odd-shaped house, feet, every furniture type and point")
        if "--build" in sys.argv: print("ok  ", run("build.py", "-o", d).split("\n")[-1].split(": ")[-1]); run("viewer.py", "-o", d); assert "<house>" not in open(d + "/index.html", encoding="utf-8").read().split("<script")[0]; print("ok   page made, title escaped")
    print("\nAll tests passed")
