# Downloaded cars -> source cars

Turns a GLB from `Downloads/cars` into the folder format of `public/cars/A7L` (car.json, comps.json, steer.json, mesh.binz, plus info.json and `tex/`).
Nothing here writes into `public/` or `src/`: the result stays in `tools/vehicle/imports/out/<id>/`.

    PY="D:/rally/geo/.venv/Scripts/python.exe -X utf8"
    $PY tools/vehicle/imports/glb.py gr86      # -> out/gr86/ and shots/imports/gr86.report.txt      3-25 s
    $PY tools/vehicle/imports/look.py gr86     # -> shots/imports/gr86.jpg                            about 10 s
    $PY tools/vehicle/imports/lamps.py gr86    # outlines of the light pieces, for the lamp config
    $PY tools/vehicle/imports/all.py           # every car of list.json, 6 at once, then shots/imports/summary.txt

## A car, step by step
1. A line in `list.json`: `"id": ["file name without .glb", real length in metres, "name"]`.
2. Run `glb.py`, read the warnings at the end of the report, run `look.py` and LOOK at the sheet: two rows as it looks, two rows coloured by class.
3. What is wrong goes into `<id>.json` (all keys below are optional). Run both again.
4. `lamps.py`, and choose the bulbs from its list by hand.

Reading the sheet: paint light grey, paint2 blue grey, livery sand, windows blue, lens green, tail lens and tail lamp red, rim light blue, disc yellow, caliper orange red,
steering wheel yellow, interior and trim brown, mirrors cyan, badge/decal magenta. In the report every material has its class with triangles and the area seen from outside; `?` = guessed.

## Keys of `<id>.json`
Car frame for all boxes and points: metres, nose at -z, +x right, y up from the ground, z = 0 in the middle of the wheelbase (after scaling and turning).

| key | meaning |
|---|---|
| `length` | real length, instead of list.json |
| `wheelbase` | scale by the wheelbase instead: for cars with a push bar or a tow hook in the length |
| `scale` | the scale itself |
| `length_without` | regex of parts/materials that do not count in the length |
| `up` | `"z"` if the file has z up |
| `yaw` | 0 or 180: overrides the nose finding |
| `drop_part` | regex of parts/materials to leave out |
| `wheels` | `{"0": {"c": [x,y,z], "axis": [1,0,0], "r": .33, "hw": .11}}`; the number is 1 if x > 0, plus 2 if z > 0, in the file's frame after scaling and BEFORE turning |
| `no_level` | do not put both axles on the ground |
| `rim_radius` | where rim and tyre are parted when they are one piece, as a share of the tyre radius (.74) |
| `no_caliper` | no search for calipers |
| `kind` | `{"material": "solid" / "glass" / "cut"}`: how its alpha is read |
| `paint` | list of materials (name or index) that are the body paint |
| `color` | linear `[r,g,b]` of the paint |
| `no_livery` | paint with a many-coloured picture is made plain paint instead of `livery` |
| `rules` | see below |
| `cabin` | `[z0, z1]` of the cabin |
| `no_steering` | no steering wheel |
| `steering_score` | how complete the ring must be, 0-36 (26); lower if a wheel is there and is not found |
| `tex_size` | longest side of pictures (1024) |
| `creases` | true/false: recompute normals of paint, glossy trim and glass with `../creases.py`. Without the key: when more than 3 % of the paint has normals over 30 degrees off its faces |
| `liners` | true/false: wheel housing liners. Without the key: where under 60 % of a housing is covered |

`rules` is a list, the first that matches wins. All given conditions must hold:

    {"mat": "name or index", "part": "regex", "box": [[x0,y0,z0],[x1,y1,z1]], "near": [r,g,b,tol], "tris": [min,max], "cut": true,
     "class": "window", "color": [r,g,b], "metal": 0, "smooth": .9, "alpha": .3, "tex": false, "name": "Suffix"}

`box` takes |x| (both sides) unless `"mirror": false`. A rule works on connected pieces; `"cut": true` works on single triangles, for cars welded into one piece.
Do not put digits or words such as led, disc, rim, red into `name`: `material()` in build.mjs decides by the name.

## Classes
paint (one CLEARCOAT, no picture), paint2 (second glossy paint), livery (police: own picture, not recolourable), window, lens, amberlens, taillens, lamp, reflector, drl, taillamp,
interior, decal, steering, undercarriage, tyre, rim, disc, hub, caliper, chrome, mirror, badge, plate, glossy, black, grille, carbon, trim, drop (left out).

## Also done by itself
Ground planes, shadows, engines that cannot be seen and doubles are left out; steered wheels are turned straight; axles made symmetric; panes that face the cabin are turned outward
(the report counts them). Licence, author and source link go into `info.json`: many files are CC-BY-NC-SA or CC-BY-NC, look before publishing.

## Known
- `BASE` in glb.py (real wheelbases) is from memory and only used for a warning.
- The housing check counts anything within 28 cm above the tyre, so it may take other parts for a liner: look at the wheel picture.
- Files over a million triangles need a lot of memory; one ran out with six at once. Then `--at-once 3`.
- Blender's Workbench showed a wrong picture on some faces in the first frame it draws. look.py draws two frames first and throws them away.

# Into the game: `car.sh` and the "bake" key

    bash tools/vehicle/imports/car.sh import gr86 ek9     # GLB + config -> out/<id>, sheet shots/imports/<id>.jpg (look at it)
    node tools/vehicle/imports/panel.mjs gr86             # (after a bake) what the driver sees behind the steering wheel, for "eye" and "panel"
    bash tools/vehicle/imports/car.sh bake gr86 ek9       # two at a time, 1.5-4 minutes a car: run it in the background
    bash tools/vehicle/imports/car.sh shots gr86          # shots/imports/<id>_game.jpg and <id>_cabin.jpg, about 50 s a car

After a change of `lamps`, `eye`, `panel` or `plate`: see which need a new bake. `panel` and `eye`: only `shots` (`eye` moved more than 5 cm: bake). `lamps`, `tips`, `plate`: bake.

`<id>.json`, key `"bake"` (gr86.json is a finished example). Car frame as above (nose at -z), except where it says Unity frame (z forwards).

| key | meaning |
|---|---|
| `tips` | ends of the exhausts `[x,y,z]`, every one that shows; `[]` for none |
| `plate` | `[height of the middle, 0]` of the rear number plate: the recess made for it (US size 330 x 165 mm), not over a badge. Not needed if the file has a plate of class `plate` |
| `rearWheel` | true when the rear wheels are of another size or another rim than the front ones |
| `lamps` | what lights up: ONLY the bulbs, LED strips, cells and projector lenses, never a whole lamp cluster as one block. Coordinates \|x\|, y; both sides are lit. `front`: ch 0 low beam, ch 1 daytime light, ch 2 high beam. `rear`: ch 0 tail, ch 1 brake, ch 2 reversing. An entry: `{"ch":0,"k":0.9, <shape>}` with one of `"lens":[x,y,r]`, `"ring":[x,y,r,width]`, `"line":[[x,y],...],"w":0.01`, `"box":[x0,y0,x1,y1]`, `"quad":[x,y,x,y,...]` (corners in order), `"glow":[x,y,rx,ry]` (a bulb behind diffusing glass), `"leds":[[x,y],...],"r":0.004`. The third brake light too (ch 1, x from 0). Colours `low high drl tail brake reverse`: LED XENON HALOGEN CORONA RED BULB_RED WHITE AMBER. Middles of the beams: `low0 high0 rear0`. `"glass": true` when the coloured glass itself is the lit surface (old cars with bulbs). Lamps no higher than 0.96 m (front 0.27-0.93, rear 0.45-1.4): tell if a car needs more |
| `eye` | driver's eye, Unity frame `[x,y,z]`; default from the steering wheel and the roof. The road must show well over the wheel, roof lining and pillar not in the way |
| `panel` | instruments that live: `{"at":[x,y,z] Unity frame, middle of the surface, "size":[w,h], "slope": how far it leans forward per metre up, "dials": 2 or 3, "look": "classic" / "modern" / "screen"}`. Needed when the file has no dials or empty ones; leave it out when its own picture of the dials looks right. It must lie on the surface (panel.mjs), under the hood, and show between rim and hood |
| `paint` | factory colour as a number instead of specs.mjs, if that looks wrong |
| `fixedPaint` | true: body wears a picture that cannot be sprayed |
| `npc` | true: also the distant versions (police cars; one more minute) |
| `weight`, `width`, `power` | share of the weight in front, body width without mirrors, engine factor |
| `bar` | police: the flashing lenses of the car's own light bar, `[[x0,y0,z0,x1,y1,z1,cell], ...]` in the car frame, cell 0 red (left), 1 blue (right), 2 white. Every triangle that is not paint and has its middle in the box becomes a flashing lens: boxes tight round the lenses, not the tray |
