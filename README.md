# Home designer: a Claude skill

Give Claude your floor plan and a few photos. Get back a 3D house you can turn on your phone, photo-real pictures of each room, a marked-up PDF for your electrician, and a shopping list for lamps, fans and furniture.

![The sample house with the roof off, rendered](docs/images/cutaway.jpg)

| Look around a room | Hand this to your electrician |
|---|---|
| ![Living room picture](docs/images/living.jpg) | ![One wall per drawing, with heights and distances](docs/images/electrical.png) |

The pictures show an invented sample house. Its file is in [`examples/sample-terrace`](examples/sample-terrace).

## What it does

| You ask | You get |
|---|---|
| "Turn this floor plan into 3D" | A web page: turn, zoom, roof off, step into each room |
| "Will this cooker hood fit?" | Checked against the cabinets around it, with what would change |
| "Where should the sockets go?" | Points placed around your furniture, each with a height and a distance |
| "Make a PDF for the wireman" | Marked plan, one drawing per wall, and a numbered schedule |
| "What lamps and fans do I need?" | Sizes, brightness and quantity per room, as a spreadsheet file |
| "Make it look real" | 360 photos of each room |

It also catches clashes: furniture in walls, doors that hit wardrobes, switches hidden behind cupboards, fans too low or too close.

## Install

**Claude app (web, desktop)**

1. Download this repo: **Code > Download ZIP**, and unzip it.
2. Make the upload file: run `python tools/package.py`, which creates `home-designer.zip`. Or zip the `home-designer` folder yourself. The ZIP must contain the folder, with `SKILL.md` inside it.
3. In Claude, turn on code execution in Settings if it is off.
4. Go to **Customize > Skills > + > Create skill > Upload a skill** and choose the ZIP. Menu names can differ a little between accounts. See [Claude's help page on skills](https://support.claude.com/en/articles/12512180).

**Claude Code**

```bash
git clone https://github.com/nikhamidi/midi-home.git
mkdir -p ~/.claude/skills
cp -r midi-home/home-designer ~/.claude/skills/
```

The first run needs internet access to npm and PyPI. In the Claude app, your network setting for code execution has to allow package managers.

## Use it, step by step

1. **Start a chat** and attach your floor plan. A phone photo of a sketch is fine.
2. **Give one real measurement**, such as "the living room is 3.1 m wide", and the ceiling height.
3. **Say what you want:**

   > Use the home designer skill. This is my floor plan. Turn it into a 3D house I can open on my phone. Ceiling is 2.8 m.

4. **Look at the first version and correct it.** Plain words work: "the sink is on the other wall", "the bedroom door opens inwards".
5. **Add photos room by room** so it matches what is really there. Include every socket, switch and ceiling point.
6. **Design one room at a time.** "King bed with storage, and wardrobes on the long wall."
7. **Plan the electrical points** once the furniture is settled, and ask for the PDF.
8. **Ask for the shopping list** with your budget and the brands you accept.
9. **Ask for realistic pictures** last, because they take the longest.

More things to say:

- "Show me two options for the kitchen."
- "I am replacing the hood with this model. Does anything else have to change?"
- "Draw each wall separately and mark the sockets."
- "I have RM1,000 for all lamps and fans. Only these brands."
- "Check the whole house for problems."

## What to prepare

- Floor plan, and one or two taped measurements
- Ceiling height, and whether there is a plaster ceiling
- A photo of each wall, and of each ceiling point
- Sizes of furniture you are keeping, and model numbers of appliances
- Who lives there, and your budget

## Run it without Claude

```bash
pip install -r home-designer/scripts/requirements.txt
cd examples/sample-terrace
python ../../home-designer/scripts/check.py house.json
python ../../home-designer/scripts/build.py house.json -o out
python ../../home-designer/scripts/viewer.py house.json -o out
python ../../home-designer/scripts/electrical_pdf.py house.json -o electrical-points.pdf
python ../../home-designer/scripts/shopping.py house.json -o shopping.csv
```

Open `out/index.html`. For realistic pictures, `pip install bpy`, run `render.py house.json -o out`, and run `viewer.py` again. [`references/rendering.md`](home-designer/references/rendering.md) has times and Python versions.

The whole house lives in one file, `house.json`. The format is explained in [`references/house-json.md`](home-designer/references/house-json.md).

## What is in the repo

```
home-designer/          the skill: this folder is what you install
  SKILL.md              the steps Claude follows
  references/           design rules, file format, intake, pictures, buying, lessons
  scripts/              checker, 3D builder, page, PDF, shopping list, pictures
  assets/               page template and a starter house
  evals/                test prompts for the skill
examples/               an invented house with its finished files
tests/                  checks for the scripts
tools/package.py        makes the ZIP to upload
docs/                   how to publish and share your own copy
```

## Limits

- These are **planning sketches**. Use a licensed electrician, and ask an engineer before touching a wall. Confirm every size on site before buying or cutting.
- Lamp and clearance figures are common guidance. Your local rules and the maker's manual come first.
- Furniture is simplified. It shows size, position and feel, not an exact product.
- Realistic pictures take roughly 1 to 1.5 minutes per room in draft and 8 to 10 in full quality on a 2-core machine.

## Privacy

Your plan and photos show where and how you live. If you fork this repo, do not commit your own `house.json`, photos or PDFs to a public copy. The `my-house/` folder is ignored by git for that reason.

## Credits and licence

MIT. See [LICENSE](LICENSE). Uses [Sculta](https://www.npmjs.com/package/sculta-3d) (MIT) for the 3D model, [three.js](https://threejs.org) (MIT) for the page, and optionally [Blender's `bpy`](https://pypi.org/project/bpy/) (GPL-3.0) for pictures. They are downloaded when needed and are not included here. Sculta is a young project, so its version is pinned.
