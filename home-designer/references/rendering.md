# Photo-real pictures

`render.py` makes a 360 photo per room, a front view and a cut-away from above with Blender's Cycles engine, on the CPU.

## Install

```bash
pip install bpy
```

`bpy` wheels match one exact Python version each. These scripts were tested with bpy 5.3.1 on Python 3.13. If pip finds no matching version, install the Python version named on the bpy page on PyPI and make a virtual environment with it. It is about 400 MB and licensed GPL-3.0. It is installed separately and is not part of this skill.

If it cannot be installed, skip the pictures. The 3D page works without them.

## Time

Measured on 2 CPU cores with the sample house:

| | Size | Per room | Outside views |
|---|---|---|---|
| `--quality draft` | 1536 x 768 | about 1 to 1.5 minutes | about 25 seconds each |
| `--quality good` | 3584 x 1792 | about 8 to 10 minutes | about 2 to 3 minutes each |

More cores shorten this almost in proportion. Run long jobs in the background. Finished pictures are kept, so an interrupted run continues where it stopped. Use `--force` after changing the design, or delete the photos that changed.

## A good order

1. `--rooms living --no-outside` in draft. Show it, and fix colours and the camera.
2. All rooms in draft. Look at every one.
3. `--quality good --force`, then run `viewer.py` again so the page picks the photos up.

## Look for

- **Camera in or against something.** Set `"photo": [[x, y], [look x, look y]]` on the room.
- **Too plain.** Real rooms have a rug, curtains, a plant and a picture. Two or three items change the picture more than sharper settings.
- **Wrong wood or fabric.** The first word of a finish's kind picks the material. Base new finishes on the right one with `like`.
- **Too dark or too bright.** Brightness is set from each picture. A room that stays dark usually lacks a lamp point.
- **Joints or dark lines** usually mean two walls overlap in `house.json`.

Pictures are an impression. Real paint, tile and wood differ, so tell people to choose from physical samples.
