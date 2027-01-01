# house.json

Contents: [Top level](#top-level) · [Rooms](#rooms) · [Walls and openings](#walls-and-openings) · [Items](#items) · [Furniture types](#furniture-types) · [Electrical points](#electrical-points) · [Finishes](#finishes) · [Adding a furniture type](#adding-a-furniture-type)

All sizes in metres. x right, y down the page, z up from finished floor. Angles in degrees, clockwise on the page.

## Top level

| Key | Meaning | Default |
|---|---|---|
| `name` | Title on the page and PDF. Do not use the address | required |
| `units` | `"m"` or `"ft"`, for labels only | `"m"` |
| `ceiling` | Ceiling height | 2.7 |
| `rooms`, `walls` | See below | required |
| `items`, `points`, `finishes` | See below | empty |
| `roof` | `{"type": "gable" or "flat" or "none", "ridge": "x" or "y", "pitch": 20, "overhang": 0.4, "side_overhang": 0.05, "rect": [x0,y0,x1,y1]}` | no roof |
| `terrace` | `true` repeats the house on both sides in pictures | false |
| `sun` | `{"elevation": 38, "angle": -28}` for pictures | as shown |

## Rooms

```json
{"id": "living", "name": "Living room", "rect": [2.9, 6.5, 6, 12], "floor": "plank"}
```

Use `rect` or, for other shapes, `poly: [[x,y], ...]`. Rooms must not overlap. Draw to wall centre lines.

| Key | Meaning |
|---|---|
| `floor` | `plank` (default), `tile`, or any finish name |
| `plank` / `tile` | Plank `[width, length]`, or tile size |
| `plank_dir` | `"x"` or `"y"`, otherwise planks run the long way |
| `wall_tile`, `wall_tile_size` | Tile the walls up to this height |
| `ceiling` | Different height for this room |
| `outdoor` | Porch, yard or balcony: no ceiling, no room view |
| `lux`, `kelvin` | Override the lighting suggestion |
| `view`, `photo` | Camera for the 3D view or the 360 photo: `[[eye x, y], [look-at x, y]]` |
| `skip_checks` | Skip the "has a lamp and socket" check |

An open-plan space can be one room or two rooms with no wall between them.

## Walls and openings

```json
{"id": "front", "a": [0, 12], "b": [6, 12], "t": 0.15, "openings": [
  {"kind": "window", "at": 0.7, "w": 1.5, "sill": 0.9, "head": 2.15, "bars": 8},
  {"kind": "door", "at": 3.4, "w": 0.9, "hinge": "start", "swing": "right"}]}
```

`a` to `b` is the centre line. `t` is thickness (default 0.1) and `h` the height. An opening's `at` is measured from `a`.

- `kind`: `door`, `window`, `slide` (sliding glass door) or `gap` (plain opening).
- `hinge`: `start` or `end`, nearer to `a` or `b`.
- `swing`: `left` or `right`, as you walk from `a` to `b`.
- Optional: `sill`, `head`, `frame` and `finish` (finish names), `bars` (number of grille bars on a window), `open` (degrees, doors).

Draw a long straight wall once. Two walls on the same line with a shared end are fine, but overlapping walls are not.

## Items

```json
{"id": "sofa", "type": "sofa", "at": [5.45, 10.1], "size": [2.2, 0.92, 0.85], "rot": 90}
```

`size` is width x depth x height, seen from the front. `rot`: 0 front faces down the page, 90 left, 180 up, 270 right. So a sofa with its back to the right-hand wall is 90. `z` lifts an item (wall cabinets, mirrors, TVs). `room` is worked out if left out.

Optional: `label` (name in the PDF and list), `finish`, `front` (clear floor to check, in metres), `price`, `buy: false` (already owned).

## Furniture types

| Type | Extra keys |
|---|---|
| `sofa` | `cushion: false` |
| `bed` | height is the headboard. `headboard` finish |
| `loftbed` | height is the top rail |
| `wardrobe`, `cabinet` | `doors`, `door_finish`, `rows`, `handle` |
| `shelf` | `shelves` |
| `table`, `desk`, `coffeetable` | `legs` finish. An equal width and depth makes a round coffee table |
| `chair`, `stool` | `seat` finish |
| `counter` | base cabinets with worktop. `sink`, `hob`: offset from the centre in metres, `top` finish |
| `island` | `top` finish |
| `fridge`, `hood`, `washer` | two doors when a fridge is wider than 0.78 |
| `toilet`, `basin`, `shower`, `mirror` | `shower` takes `screen: false` |
| `tv`, `picture`, `curtain`, `rug`, `plant` | |
| `tank`, `car` | outdoor |
| `box` | anything else. `round` for edge radius |

An unknown type becomes a plain box, so nothing is lost while you decide.

## Electrical points

```json
{"id": 4, "kind": "socket2", "at": [2.05, 0.075], "z": 0.9, "feed": "loop", "for": "desk"}
```

| Key | Meaning |
|---|---|
| `kind` | Ceiling: `lamp`, `fan`, `fanlight`. Wall: `socket`, `socket2`, `switch`, `wallfan`, `aircon`, `heater`, `data`, `db`, `meter`, `water`, `walllamp` |
| `status` | `existing` or `new` (default) |
| `feed` | `"DB"` for its own circuit, otherwise `"loop"` or a description |
| `for` | What it serves. Printed in the schedule |
| `z` | Height. Defaults: sockets 0.3, switches 1.35, aircon 2.3, wall fan 2.0 |
| `room` | Give it for points on a shared wall, so it lands on the right side |
| `inside` | Id of a cabinet it is meant to sit in, so the checker accepts it |
| `size` | Fan blade span, or lamp diameter |
| `drop` | How far a fan or pendant hangs down |
| `gang` | Number of switches on the plate |
| `light: true` | A `fan` that also has a lamp |

## Finishes

Built in: `wall`, `ceiling`, `white`, `cream`, `black`, `grey`, `oak`, `walnut`, `plank`, `linen`, `greyfabric`, `accent`, `rug`, `tile`, `walltile`, `stone`, `concrete`, `steel`, `chrome`, `ceramic`, `mirror`, `glass`, `screen`, `leaf`, `glow`, `roof`.

Recolour one, or add your own based on an existing one:

```json
"finishes": {"wall": "#eef0ea", "sage": {"like": "cream", "color": "#8b9a80"}}
```

`like` decides how it behaves in pictures: wood grain, fabric weave, metal and so on.

## Adding a furniture type

Add a function to `scripts/furniture.py` named `t_<type>(w, d, h, it)`. Return a list of `(Sculta expression, finish)` in the item's own frame: centred on the floor, front towards -Y. The helpers `B` (box by limits, optional rounding), `Cy` (cylinder) and `Tu` (tube) cover most furniture. Tube points must sit further apart than about 1.6 times the radius.
