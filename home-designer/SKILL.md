---
name: home-designer
description: Plan, draw and check a real home from a floor plan, sketch or photos. Builds an interactive 3D house page, photo-real 360 room pictures, an electrician's PDF with every socket, switch, lamp and fan marked wall by wall, and a lamp, fan and furniture shopping list. Use this whenever someone shares a floor plan or room photos, asks to see their house or a room in 3D, wants to lay out or restyle a kitchen, bedroom, bathroom, living room or office, asks where sockets, lights, fans or aircon should go, asks whether an appliance or piece of furniture will fit, needs drawings for a wireman or contractor, or asks what lamps and fans to buy, even if they never say "design" or "3D".
license: MIT
compatibility: Needs code execution with Python 3.10+ and Node 18+, plus npm and PyPI access on first use. Photo-real pictures also need Blender's bpy module.
---

# Home designer

Turn a floor plan and a few photos into one house file, then make everything from that file: 3D page, pictures, electrician's PDF, shopping list. One source means a moved wall or a swapped cooker hood is right everywhere at once.

`SKILL` below means the folder holding this file. Work in the user's own folder, never inside the skill.

## The loop

1. **Collect** what exists: plan, photos, sizes, constraints.
2. **Write `house.json`**: rooms, walls, openings, furniture, electrical points.
3. **Check** it with the clash checker and fix every error.
4. **Build and show** the 3D page early. People correct a picture far better than a list.
5. **Change one thing at a time** as they react, re-checking each time.
6. **Make the handover files** once the layout settles: PDF, shopping list, pictures.

Most of the value is in steps 1 and 5. Ask little, show early, and keep the house file correct.

## Set up (once)

```bash
pip install -r SKILL/scripts/requirements.txt     # shapely, reportlab, numpy
node --version                                    # 18 or newer
```

If pip refuses on a managed system, use a virtual environment or add `--break-system-packages`. The 3D builder fetches Sculta 0.6.0 through npx on first run. Install `bpy` only when the person wants photo-real pictures.

## Step 1: collect

Read `references/intake.md` before asking anything. In short: get the plan, one known real measurement to fix the scale, the ceiling height, which walls may not move, and photos of what stays. Ask at most three questions at a time, and start drawing from sensible defaults while they answer. Say which sizes are guesses.

## Step 2: write house.json

Read `references/house-json.md` for the format and every furniture type. For a first draft, copy the shape of `assets/starter.json`. Key facts:

- Metres. x goes right, **y goes down the page**, as on a printed plan.
- An item's `at` is its centre. `rot` is clockwise on the page, and at 0 its front faces down the page.
- Mark each electrical point `existing` or `new`, and give new ones a `feed`: `DB` for its own circuit, anything else for a loop.
- Show sizes in the units the person uses (`"units": "ft"` changes the PDF labels), but store metres.

## Step 3: check

```bash
python3 SKILL/scripts/check.py house.json
```

It finds furniture in walls, blocked doors, doors that hit things, sockets and switches hidden behind furniture, fans too low or too close, tight walkways, and rooms without light. Fix every ERROR. Tell the person about each WARN in plain words and let them choose. `references/design-rules.md` has the sizes behind the checks and the judgement calls the script cannot make. Read it before proposing a layout.

## Step 4: build and show

```bash
python3 SKILL/scripts/build.py house.json -o out     # out/house.sculta and out/house.glb
python3 SKILL/scripts/viewer.py house.json -o out    # out/index.html
```

Look at it yourself before sending: open the page in a headless browser and screenshot the outside, the plan view and every room that changed. If no browser is available, run `npx -y sculta-3d@0.6.0 render --scene --view iso --size 1200 -o out/check.png out/house.sculta`. Things that pass the checker can still look wrong, such as a camera facing a wardrobe or cabinets at odd depths.

Then give them the page in whichever way this environment supports: a hosted page if you can make one, otherwise the file. With photos, `index.html` and the `photos` folder must stay together. It loads three.js from a CDN, so it needs internet.

## Step 5: change things

Edit `house.json`, then check, build and look again. Keep a copy of the last version they liked. When a change has a side effect, say so in the same message ("this hood is deeper, so it will stick out past the cabinets beside it"). For a real product, use the maker's drawing rather than the shop listing. Shop pages often mix up body height and total height.

Offer two or three options with a recommendation when taste decides, and one answer when the facts decide.

## Step 6: handover files

```bash
python3 SKILL/scripts/electrical_pdf.py house.json -o electrical-points.pdf
python3 SKILL/scripts/shopping.py house.json -o shopping.csv
python3 SKILL/scripts/render.py house.json -o out --quality draft   # then viewer.py again
```

- **PDF:** marked plan, then each wall as seen from inside the room with a small key plan, then the schedule and a checks page. Before sending, compare every *existing* point with the person's photos. A wrong existing point destroys the electrician's trust in the rest.
- **Shopping list:** sizes and suggested lamp output. Read `references/shopping.md` before recommending products. Prices and stock need a live search, and the person's brand list is a hard limit.
- **Pictures:** read `references/rendering.md` first, because full quality takes minutes per room. Draft one room, show it, then do the rest.

## How to talk to the person

They are usually not a designer or an engineer, and often on a phone. Lead with the answer, use their words for rooms, and keep replies short. Explain a term once if the tradesperson will use it with them (DB box, loop, RCD). When they say something looks weird, it does: change it instead of defending the rule.

## Limits to respect

- This produces planning sketches. It does not replace a licensed electrician, structural engineer, plumber or the local authority. Say so when the topic is load, wiring, gas, waterproofing or removing a wall, and never tell someone a wall is safe to remove.
- Never tell an untrained person to open a DB box or touch the meter. Point them to their electrician or power company.
- Floor plans and photos of a home are private. Keep the address, names and meter numbers out of anything shared, and do not make a page public without a clear yes.
- State which sizes were measured, which were read from a plan, and which were guessed.

## When something goes wrong

Read `references/lessons.md`. It lists the mistakes this workflow really produced and how to avoid them.
