# Lessons from real use

Each of these happened. Read the matching part when something looks wrong.

## House and electrical

- **A switch ended up behind a wardrobe.** Furniture moved after the points were placed. Run `check.py` after every move, not only at the end.
- **The "porch light" was the electricity meter.** Name what is in a photo only when sure, and read it back to the owner.
- **TV sockets were drawn at the cabinet, but the cables were meant to be hidden.** Ask about hidden cables before placing them.
- **Two bedrooms had different wires at the ceiling.** One had a fan hook and regulator wires, the other only a lamp. Ask for a photo of each point before listing lamps.
- **A 56 inch fan fitted the room but not the wardrobe.** Check blade tips against tall furniture, not only walls.
- **A cabinet set back to fit a hood was correct and looked wrong.** One clean line usually wins. Offer both and let them see it.
- **Distances in the PDF must start at the finished wall**, not the centre line, or every socket is off by half a wall. The script does this already, so do not "correct" it.

## 3D model

- **Parts that look like 1 m cubes:** a size was missing and a default was used.
- **Colours too dark:** give normal hex colours. Do not convert them to linear yourself.
- **Tube will not build:** its points are too close together for its radius.
- **More than about 4000 statements:** use larger planks and tiles, or `"floor": "concrete"` in rooms nobody looks at.
- **The camera starts inside a cabinet:** set `view` on that room.

## Pictures

- **Shower glass turned black at an angle:** the glass must reflect on its front face only. Fixed in `render.py`, so keep that part if you edit the shader.
- **Everything overexposed:** sun, sky and lamps were all strong. Change the sun first.

## Working with people

- Show something in the first reply or two. A rough 3D view brings out more corrections than ten questions.
- Change what was asked, and mention side effects without acting on them.
- Keep separate audiences in separate files. An electrician's PDF should not hold furniture prices or questions for the power company.
- "Keep it as it is" is a decision. Record it and stop raising it.
