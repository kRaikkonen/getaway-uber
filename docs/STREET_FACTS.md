# Street facts: what a person sees of each building from the street

One JSON file per observer in `tools/city/street_facts/` (`downtown.json`, `east.json`), a list of rows, one row per building:

    { "osm": "way/123456",            // id in D:/rally/geodata/slc/osm/buildings.json; found by street, side and order along the block
      "name": "Kearns Building", "seen": [["MLk2w4l98jU", 372]],   // video id and second; or "photo:kearns/2.jpg"
      "sure": 0.9,                    // how sure the match building <-> picture is. Below .6: leave the row out
      "type": "oldbrick",             // a key of TYPES in tools/city/facts.py
      "levels": 10,                   // counted, only when countable
      "col": "#b9a78c", "lay": "brick|plaster|stone|concrete|metal|board",   // main wall as seen in open shade, display colour
      "col2": "#5a4a3c", "where2": "ground floor | corner towers | spandrels | top floors",
      "bay": 3.2, "w": 0.5, "h": 0.6, "sill": 0.22, "pan": 2, "tr": 0,       // window rhythm: metres per bay, share of bay and storey
      "tint": "#8fb4c4", "mir": 0.2, "frame": 0.1,                            // glass colour, how mirror-like, frame 0 dark .. 1 white
      "gf": 1, "awning": "#803020", "canopy": false,                          // ground floor 0 as above, 1 shops, 2 lobby
      "signs": [{"text": "ALTA CLUB", "face": "N", "at": "above door|parapet|blade|pole", "col": "#ffffff", "bg": "#203040"}],
      "crown": "flat | cornice | setback | mansard | arched parapet", "balcony": "none|all|every2|every3",
      "hand": 0,                      // 1 when its shape cannot come out of these numbers and it deserves a hand model
      "note": "one short sentence on what makes it recognisable" }

Order of trust for looks: street facts, photo_facts, OSM tags, aerial colour, default of the type. Shape and height always come from the lidar.
Only facts are written down. No video frame is downloaded, saved into the project or used as a texture. Google Street View, Google Maps, Google Earth and 3D Tiles are not a source.

# Street dressing: planters, road works and the like

`tools/city/street_facts/dressing_downtown.json` and `dressing_east.json`, a list of rows, one per object or run of objects:

    { "kind": "...", "p": [[x,z],...],   // metres in the game's frame: one point, or the line the run follows, or the closed outline of a bed
      "h": 90,                            // compass degrees its front looks to, for single objects
      "size": [w, d, h], "col": "#..", "seen": [["ypB8tCnoslk", 191]], "sure": 0.8, "note": "" }

Kinds: `bed` (planted bed; outline; add "edge": stone|concrete|brick|none, "edge_h", "plants": shrubs|flowers|grass|mixed, "flower": colour), `planter` (free-standing pot or box),
`jersey` (concrete barrier run), `water_barrier` (orange and white plastic run), `barricade` (striped board on A-frames), `panel` (big striped board, as at a closed street),
`cones`, `drums` (orange barrels), `fence` (site fence; "mesh": colour or none), `scaffold` (on a building; "osm"), `crane` (tower crane; "size" = jib, 0, height), `works_sign` (orange diamond),
`cabinet` (utility box), `statue`, `bollards` (run; "chain": true|false), `bench`, `bike_rack`, `flag` (flagpole; "col" or "flag": us|utah), `banner` (on lamp posts), `awning_tables` (pavement cafe),
`string_lights` (run, across or along the street), `hydrant`, `newspaper_box`, `kiosk`, `fountain`, `sculpture`.

Permanent things first (beds, planters, bollards, cabinets, statues, flags). Road works belong to one time: use those of the video ypB8tCnoslk (early 2025) and leave out what only older videos show.
Position: from the building beside it, the kerb and the aerial photo (D:/rally/geodata/slc/naip, 0.4 m), good to about 2 m.
