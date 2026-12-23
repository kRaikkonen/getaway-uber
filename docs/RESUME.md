# Where the work stands (2026-12-22, stopped because the user restarts the machine)

Everything was stopped on purpose. All JSON and packed files were checked after stopping: none damaged, the code type-checks.

## Start again
- Playable build: `npx vite preview --host 127.0.0.1 --port 5182 --strictPort` (serves `dist/`, the whole version released before the brick colour fix)
- Live code: `npx vite` (5180). Test servers: `tools/vite.still.ts` (5181), `tools/vite.try.ts` (5185). Google comparison: `node tools/serve.mjs play_google 5184` (contains the key: local only).
- Release: `bash tools/release.sh` builds, tries phone and desktop tier headless, checks that no key is inside, then copies into `dist/`. **Not yet released: the brick colour fix** (already in public/city and src/city). The last run was stopped before it copied anything.

## Open steps
1. `cd D:/rally/geodata/slc && python -X utf8 fetch_south.py`: OpenStreetMap strip for 600 South (about 2 MB, overpass-api.de, **approved by the user**). The server answered 502; `osm_south/` is still empty. Four files are needed: buildings, places, street, land.
2. City: wide bake in its own folder, x to 4236, z to 924, reading osm_east and osm_south, current street_facts; then test and publish to public/city. Dressing solids: `tools/city/.cache/dressing_solids.json`.
3. Landmarks, one defs file per modeller, nobody else edits it (kit.py belongs to the first modeller):
   - first modeller: Brigham Apartments (way/35967531, way/35967550), then campus buildings
   - `defs/west.py`: Salt Palace with its white tower, Abravanel Hall, Hyatt Regency, 99 West, Hilton, The Worthington, World Trade Center (nothing saved yet)
   - `defs/main_old.py`: Alta Club, First Presbyterian, Eagle Emporium, 143 and 170 South Main, Beneficial Tower, 215 South State, Zions Bank 700 East (nothing saved yet)
   - `defs/shops.py`: Trolley Square, Smith's, Whole Foods (nothing saved yet)
4. Street observers: `east.json` (127 rows) + `dressing_east.json` (105): Smith's and Trolley Square first, then 400/500 South, 700 East, 1300 East, South Temple up to x 1450. `campus.json` + `dressing_campus.json` (x above 1450): not begun. Downtown is done (157 facades, 181 things).
5. `D:/rally/geo/.venv/Scripts/python.exe -X utf8 tools/city/dressing.py` after new dressing rows.
6. Not tried in the picture yet: the changed car theft (you sit in the parked car, police reinforcements 8 s later), extraction, pink slip race, a real iPhone.

Evidence for Trolley Square (Commons, viewed only): "Salt Lake City, Utah (2021) - 176.jpg" (Another Believer, CC BY-SA 4.0); "Salt Lake City (UT, USA), Trolley Square, Weather Forecast Tower -- 2022 -- 171045.jpg" (Dietmar Rabich, CC BY-SA 4.0); "Trolley Square water tower (36429900650).jpg" (Ben P L, CC BY-SA 2.0). Water tower at x -128, z 744.

Rules that hold: no Google imagery as reference; videos watched in the player only; ask before any other download and before every upload; no commits unless asked.

## Later, not now (user, 2026-12-22)
All building models (landmarks and generic houses) are to go through a PBR pipeline later on. The user said there is no hurry: finish shapes, facades and the wider city first; do not start it without the user's word.

## Areas the user plans to add later (2026-12-22)
Sugar House, Chinatown Supermarket, "Strata 99" (the user's own spellings: "sugarhouse 区域, chinaton super market, strata 99"). All lie outside the present data boxes: positions must be looked up in map data, not remembered; new lidar, aerial and OSM downloads need the user's yes. Comes after downtown to the full University of Utah.

## Buildings the user asked for by name (2026-12-22), who has them
- Seasons at Library Square (way/415862616), Moda Newhouse (way/593162254): east observer, observes and models, defs/apartments.py
- Building 72, EAE (way/33633009): campus observer first, then the first Landmarks modeller
- Marriott Library (way/33632388): model exists since 20:38, not yet checked
- Chapel Glen 802-804, Sage Point (5 blocks): campus observer, then the west-side modeller, defs/housing.py
- tools/city/treewalls.py must be called by furnish.py in the next bake (false trees)
- Campus Store (way/33633164): first Landmarks modeller; Union (olpin_union) and WEB (warnock_engineering): models exist, to be checked against east.json
- Peterson Heritage Center (way/33967918): west-side modeller, defs/housing.py, before Chapel Glen

- User, 2026-12-22: no separate A4 in the game; the existing S4 is enough.

- User, 2026-12-22: no photo of Smith's Marketplace; its east, west and south walls stay plain until a source turns up.

- User, 2026-12-22: Building 72 (EAE) has two rows of domed roof lights on its west terrace: confirmed from memory.

- 2026-12-22: the user pointed at two campus blocks (screenshots of Google's 3D view: not used, only the names of the buildings). Law school to Pioneer Theatre: Price Theatre Arts, solar carport, Eyring, Thatcher with the campus modeller. South campus (Huntsman Center, Fine Arts Museum, business, Architecture, Art, Social Work, Sorenson, Central Garage): defs/campus_south.py.
- House number 814 is on Sage Point 295 S Fort Douglas Blvd (video tt9HbGd66js, 18-24 s).
- tools/release.sh ships only the landmarks named in tools/city/.cache_east/index_baked.json: copy public/city/landmarks/index.json there when a bake starts, so that no model stands inside a plain house.
- User, 2026-12-22 evening: stadium model is wrong, rebuild (own agent, defs/stadium.py). Street details wanted as real: kerbs, raised pavements, grass, poles, fences, speed bumps, road symbols, TRAX curbs, gutters, bumps (city agent). Seams between ground materials need clean edges, a gap, bent normals; normal maps come later. TRAX stations to be modelled properly (defs/trax.py).

## Paused 2026-12-22 about 22:00 at the user's word (usage limit). Start again only when the user says so.
Playable: dist (5182) = wide city, 73 models, tests 44/44. Agents, all stopped, each can be resumed by SendMessage with its id:
- a3563f2a5c39aa354 city: material seams (clean edges, gap, bent normal), kerbs and pavements, TRAX curbs, speed tables; then road symbols, fences, poles, drains, bumps. Its src/city and tools/city edits may be half done: run tsc and the tests before any release.
- ab3017900ba1e5cab stadium rebuild (defs/stadium.py). a0e7248661bedf0b9 south campus (defs/campus_south.py).
- a58a9f75e08cc5494 campus: Price Theatre, carport, Eyring, Thatcher, Skaggs, Stewart, Presidents Circle (campus4.py). a89a7cbb03d07f859 campus observer.
- a43b35253740dda5b Smith's other sides, tram 801, Smith's sign, then TRAX stations (defs/trax.py), then east_side.py.
- a43e516b689f5e12b church corner, Monson Center, defs/downtown_east.py. a6f84ad2d51652d62 observer: 1300 East, 400 South, 1100 East, 900 East (tab-21).
- a6bb692e4060c068c stalled: Gateway Heights 806/807, stone hall, Fort Douglas (defs/fort_douglas.py), nothing saved.
The user's next areas, to be exact (named by screenshots of Google 3D: those are not used, only the names and places):
1. 1300 East / 500 South: Friendship Manor, The Summit (Yugo), First Unitarian Church, the houses of Douglas St and 1300 East.
2. 700 East between 200 and 300 South: Bonneville Tower corner, Mt Tabor Lutheran, Belaire Gardens, 2nd & 7th Marketplace (Sprouts, Ross), Kathmandu Grill, McDonald's, Markea Court, Council Crest.
3. 500 East / 300 South (Broadway): the apartment block at about 250 S 500 E, The Other Place, Buds, Roux, Urban Lounge, the fire station, Phillips Gallery, the art museum in the old church.
4. "250 S 500 E #18", asked for by address. 5. Moda Newhouse (done, sides plain) and the Trader Joe's beside it.

## State 2026-12-22 23:40 (newest; older "Paused" notes above are outdated)
- Released to 5182: rally-game HUD/menu look (src/ui/cluster.ts, pace.ts), cameras near/far/driver/bonnet/above, cockpits, wipers, lens rain, weather (clear/light/heavy/snow/random, F5-F7). Garage and paint unchanged on purpose (tools/.keep_paint).
- City in the release is still the bake of 21:39. New models wait for the next bake: stadium, Smith's, 7 TRAX stations, Moda, Seasons, Sage Point, Monson, Huntsman.
- Not done: wipers seen from outside do not move; mirrors show plain sky; real iPhone untested.
- Running: a3563f2a5c39aa354 city, a43b35253740dda5b user's named buildings (defs/east_named.py), a6f84ad2d51652d62 observer areas 3-4.

## 2026-12-23 00:30
- Windscreen water, wipers, lens drops and puddle sound now follow D:/rally/RallyWeb_src_backup_1223a (three-way merge; our state before it: tools/.before_rain2). Pictures: tools/rain.sh, free camera: tools/views.sh.
- City of 23:58 released (91 landmarks). Running: city agent thins the ground for phones and bakes again with 23 more models; modeller builds 22 old houses (defs/east_houses.py).
- Open: phone tier shows motion blur grain in hard turns; phone download about 38 MB until the thinner ground is in.

## 2026-12-23 00:55
- Released: thinner city (bake 00:31, 114 landmarks; lite download 31.5 MB). tools/lmviews.py <sheet> id:side takes pictures of landmark models.
- Next bake: 22 old houses (defs/east_houses.py), campus round (agent a58a9f75e08cc5494), road signs/fences/poles/drains (agent a3563f2a5c39aa354), garage in front of Langton House, dressing at Temple Square by distance.


## 2026-12-23 01:30
- Released 01:03: no doubled signal masts (furnish.py twin rule), free car choice (garage settings row), photo mode on 0, save game really kept in localStorage.
- Police building: tools/landmarks/defs/police.py, id public_safety, near 17.5k / far 0.7k triangles, pictures shots/police.jpg. Not in the game until a bake drops ways 230597962, 1526308494-96, 1427782429. East side unseen (repeats the stone bands). Camera solving from photos: tools/landmarks/.cache/fitpsb.py.
- User wants everything round the Trolley TRAX station (x -640..60, z 180..690) and the places named on 12-22 (The Other Place first) exact. Observer writes docs/observed_trolley.md, then docs/observed_named.md; modellers: trolley_north.py, trolley_south.py; city agent: street round. After that: corrections to the named places.

- Rally windscreen water: newest source is now D:/rally/RallyWeb_src_backup_1223b (only src/car/glassWater.ts differs from 1223a: less water, drains sooner, puddle breaks up at once). Not ported here; the user has not yet accepted it in the rally game. Take glassWater.ts and wipers.ts together.

## 12-23 03:10: the first run on the user's iPhone lost the GPU
- Seen: "GPUDevice.createCommandEncoder: Unable to make command encoder" behind the 被捕 sheet, the garage still in the picture: lost in the first frame of the first run. Cause not proven; that frame made 170 MB of city buffers, some 50 MB of textures, most city shaders and the 12-million-texel shadow map in one piece, while the page itself held 530 MB.
- Now: src/render/upload.ts (`settle`: city geometry up in pieces while loading, the page's copies freed; `once`: pictures dropped after upload; nothing may read those arrays later), warm.ts puts the city in view so that its shaders are made while loading, fields.ts makes the shadow map in strips, src/core/recover.ts restarts the page after a loss (note in localStorage getaway.lost; each loss in the last day lowers the pixels). Page 150 MB, first frame 2 MB; the GPU still holds some 590 MB.
- Measure: `node tools/shot.mjs <url> --pre tools/gpumem.js --do 'return __mem(40)'`, `--heap file` + `node tools/heaptop.mjs file`.
- Next if it is lost again: lighter GPU side (MSAA 47 MB, two sky pictures 32 MB, float positions, landmarks 54 MB and growing with every shop).
- Site: getaway-cef.pages.dev, small upload pieces (tools/small_uploads.cjs).

## 12-23 03:40: Trolley Square area released
- New city (212 landmarks) with the whole block round the Trolley station: defs/trolley_north.py, trolley_south.py, trax.py. Twelve north and ten south buildings nobody has seen keep the generated houses (UNSEEN, MASSES).
- In work: campus_1300e.py (1300 East, B&D), south4th_east.py (400 South 700 to 1000 East), docs/observed_named.md (The Other Place, no. 18, Moda Newhouse). Limits per shop: ~3000 near, < 300 far triangles (phone memory).
- After a bake is copied: rebuild all TRAX stations and rice_eccles on the new ground, then tools/release.sh, node tools/site.mjs, tools/deploy.sh.
- The Other Place rebuilt (defs/named_exact.py, 2670/148 triangles) from DvCjMCfwuxw 1640 to 1641.5 s and the lidar; waits for the next bake (its rear part way/595951106 is now left out of the generated houses). Unknown: rear entrance, east wall. Next there: Roux (wrong kind), 457 East (orange fascia), the corner with no. 18.
- 04:3x: released with 240 landmarks (1300 East, 400 South 800 to 1000 East, The Other Place). Next bake: the corner of 500 East and 300 South (apts_250s_500e = "no. 18") and corrections (The Landing, First Unitarian, Friendship Manor, Stansbury). Vertex packing waits in src/city_pk.
- 05:xx: code-only release online: vertex packing (src/city/pack.ts), half-size sky_cloud on lite. Lite now 170 MB buffers, 375 to 396 MB textures, page heap 120 MB. A closure beside large arrays had held 42 MB (buildings.ts pointsOf); tools/heapwho.py <heapsnapshot> lists who holds what. KEEP=1 tools/release.sh = code only, models of the last release stay.
- Next bake contains: corner of 500 East and 300 South (defs/named_exact.py), corrections (defs/named_fix.py), lot behind The Other Place, 648 false trees out. dressing.json and tex/signs.png must go out with it.
- Released with 257 landmarks (corner of 500 East and 300 South, corrections, lot behind The Other Place, false trees out). Waiting for the next bake: 18 of defs/south4th_south.py and south2nd.py, later defs/south3rd.py.
- Online: fix for landmark numbers over 255 (12 bits pattern + 4 bits number in lp.w; limit 4096 landmarks, window tables 8192 rows each: 3517 and 3682 used with 319 landmarks, so about 700 landmarks fit). src/core/net.ts: every fetch reads again after 8 s of silence or a 5xx (images through <img> do not).
- Released with 319 landmarks (400 South both sides, 300 South, Trolley Square sign). tools/newcity.sh = checked bake into the game and dist; tools/publish.sh = dist online and checked. Next bake: defs/side_200_500e.py (21), defs/broadway_mid.py (31).
- Released with 372 landmarks (Broadway, churches, old flats; moss_old added by hand). judge.bin.gz in dist is the old one until the bake with main_street. newcity.sh takes BAKE= and INDEX=. Next bake: south_temple, main_street.
- Released with 434 landmarks (south_temple, main_street). tools/views.sh: ground height repaired (the arguments of query.ground were in the wrong order), heights are now above the real ground. Next bake: downtown_cross, state_street.
- NEXT BAKE (order not sent yet, waits for 300 and 400 South in downtown_cross.py): add defs/state_street.py (22, finished) and all of downtown_cross.py. For the city agent: tall poplars directly before Astra Tower and the Marriott on State Street (shots/state_1.jpg) look false (lidar from the time of construction); check by lidar/NAIP.
- Bake with 489 landmarks started 09:00 (own index copy). FOR THE BAKE AFTER IT: defs/downtown_gaps.py (american_towers corrected, e200s_205, liberty_citywalk, tower_102, karve_broadway, wasatch_touring, later 257 E 200 S) and defs/street_rest.py; the plaza west of American Towers: ground lies about 3 m under the paved surface, seen from Main Street.
- Released with 489 landmarks (downtown streets, State Street). Lite: buffers 186 MB, textures 396 MB, peak 582 MB: every batch adds about 4 MB; think about the iPhone before the next ones. Street axes for pictures: 200 South z -88, 100 South z -330, State x -1536.
- dressing_downtown.json: crane at 218 S 200 E out, Spitz tables to z 134.2.
- GPU memory: the roofs field (1 m, whole city) is now one byte a texel, height over the ground field, sqrt scale (render/fields.ts overGround): -11.5 MB, shadows and lamps by day and night the same. Peak after 5 runs 571 MB. tools/runs.txt = five runs through ALL tiers (G.game.barred must be overridden, or midnight and red alert do not start with a new save: earlier "5 runs" were mostly day). tools/views.sh: TIER=midnight.
- Next candidates if the iPhone needs more: lampA to rg11b10 (11 MB, needs a feature), scene and MSAA to rg11b10 (about 30 MB, look at banding in the sky), the garage's maps while out (21 MB; the garage look must not change).
- Released: ground pieces without a street now have a height range (src/city/ground.ts), 151 of 765 had been missing in some views. Desktop raid 0.46 to 0.97 M triangles by starting place (-477,155 is the densest).
- User 12-23: breakdowns that need cranking are OFF (game/data.ts STALLS = false; SurvivalSim.stalls). Misfires, running dry and the driver's own switch-off (hiding) stay. Set STALLS true to bring them back, texts follow.
- RELEASED 511 landmarks (12-23): 22 new (Heart of Gold row, Deseret Building, Sinclair, Maverik, Wilshire, 102 Tower, Karve, Liberty Citywalk ...), American Plaza as a deck with steps. Tests 48/48, 5 runs through all tiers peak 575 MB, lite 4 ms on this PC.
- newcity.sh now ships the bake's own outlines.json and holds back (HOLD) models a modeller touched after the bake's marks were taken: they stay as last released until the next bake. Waiting for it: 15 rebuilt early models (defs/early_again.py, towers_main, glass, west2, main_old2; far levels of temple, city_county, salt_palace); city_creek grew (white building), masonic_temple outline to z -549.
- RELEASED the second 511 bake (ready_511b, 12-23): 17 rebuilt early models (14 fronts, 3 far levels), arch=2 shader fix (material.ts inside(): max(...,0), square window feet). 48/48, peak 574 MB. City agent corrects street signs without a name (25 showed "100 South"), lane jumps, Masonic lawn, low houses east of City Creek, for the next bake. Modellers: hospitals (docs/observed_medical.md), south campus (docs/observed_south_campus.md).

## Phone memory, second round (12-23: "iPhone 还是会爆显存断显卡，但是 ipad 流畅")
GPU memory of the lite tier over five runs, all tiers: 574 -> 331 MB (372 where the browser has no transient attachments; 446 without ASTC). Not yet confirmed on the real iPhone.
- `src/render/squeeze.ts`: still pictures become ASTC 4x4 on the phone's own GPU right after upload (`squash(t, alpha)` in `upload.ts`; `thrift()` hooks three's `updateTexture`). Only pictures that never change. `trial()` reads a small one back first; a GPU that reads something else keeps the originals. Quality: `tools/astc/put.mjs` + `squeeze.html` + `tools/astc/decode.py` (WSL, Mesa's own decoder). This PC cannot read ASTC: `?lite&squash=sim` shows what a phone sees, `squash=off` the originals. `tools/gpumem.js` counts the simulated ones as a phone would hold them.
- `landmarks.ts`: only the simple shapes stay on the GPU; whole models wait packed and are written into a fixed room (420 000 vertices on phones) from 270 m on. More models now cost only their simple shape. `marks.settled` tells when all near ones are in.
- Scene target: multisampled colour is discarded (`storeMultisampledColorBuffer: false`: no memory where transient attachments exist). Street lamp map rg11b10. No canvas depth buffer. Shadow colour one byte.
- `core/tally.ts` + `core/recover.ts`: the loss screen names stage, message, MB textures+buffers (peak), shaders made, seconds, `t` = transient attachments. A page the system closes is noticed by its pulse at the next start and shown on the loading screen. `strain` 1: 0.72 of the pixels, 2: half and no MSAA (`?strain=` to test).
- Reserves if it still breaks: 16-bit indices by pages with baseVertex (-15 MB, needs a patch of three's draw), `shade` in one byte (-11), car sheet, PMREM source cube (-4), ground streamed like the landmarks (up to -35).

Start of a raid (user, 12-23: "进游戏现在默认在uof u stadium停车场spawn"): always `STADIUM` in src/game/raid.ts, Rice-Eccles west car park, aisle, facing the stadium; the old random street start is only the fallback. The stadium garage (way out) is 100 m away.

Modelling (user, 12-23): "把当前的完成后可以不建了". After the 525 bake no new building models until asked.

## Language and choosing a car (12-23, online)
- English for everybody, 中文 in the settings (localStorage `getaway.lang`, `?lang=zh`). Texts are written in Chinese inside `T('…')` / T`… ${x}` (`src/core/lang.ts`); their English is in `src/core/en.ts`. A new text needs both: `tools/lang/wrap.py` (lists, `--write` wraps) then `tools/lang/check.py` names what has no English. The tests read the Chinese. Place names of city.json are translated when read (cityQuery.ts). The letters painted on the rivals' cars stay.
- Garage: arrows beside the car, swipe over it, arrow keys, a heading over the row of names; the arrows pulse until a car has been picked (`profile.chose`). Who has never picked one starts in the WRX (`Garage.setTrial`). Pictures of every screen: `tools/langshots.sh en 852x393 x`.

## Pay, police, controls (12-23, online)
- RELEASED 525 landmarks (last batch). Modelling is stopped until the user asks.
- Pay: heists 2000-2900 / 4600-6400 / 9500-13000 / 18000-25000, hijack 1500, boss prizes 4000 / 7000 / 12000 / 22000 (data.ts). Fares unchanged.
- Police match the player's car (`rival` in police.reset, MATCH in police.ts), more units, roadblocks from 2 stars, three attackers from 3 stars. Measure: `src/game/tools/cars.ts real 20`: day WRX out 75 % caught 20 %, midnight 35/45, redalert 0/95 (bot). Easing: tiers in data.ts.
- Gamepad: nitro B and RB, impound moved to D-pad right, pads the browser does not know are read with the same numbers. Page: src/ui/controls.ts (garage bar, pause); start tips for the first 3 runs (localStorage getaway.tips). Checks: tools/padcheck.sh, tools/ctlshots.sh. Language button in the garage bar; hidden in settings during a run (switching reloads the page).

## Snow off, campus green, git (12-23, online)
- Snow is off until it looks better (user): `SNOW_ON` in src/render/weather.ts. `?snow=` still shows it for work on it. A saved "snow" plays as clear.
- Campus: tools/city/campus_green.py reads bushes from the lidar (1040) and fills the mapped beds (28000 low plants, species unknown) into street_facts/greens_campus.json, dressing.py takes it along; no bake needed. Plants (src/city/dressing.ts) fill the nearest squares first; bushes have a dark core.
- blank_walls.py: 31 low things only the lidar knows had house windows; now plain walls. dry_water.py: dry basins and the bed before the library were drawn as water. Both work in every bake (houses.finish_rows, scene.py) and corrected the baked files in place.
- Still plain generated houses on campus, the biggest: Gardner Commons, Eccles Business Building, Garff, Lassonde, Kahlert Village, Impact Epicenter, Student Services, Sutton, Browning, Kennecott, Languages and Communication, Architecture, Art, Social Work, Price Museum. No new models until the user says so.
- Git: repository prepared (.gitignore, README.md), nothing committed. Commit and push only after the user's yes.

## Trees no longer jump, minimap zooms with speed (12-23, online)
- Cause: a tree switched in one frame between fine model, plain model and picture, and the choice was renewed only every 7 m, so several jumped together (worst on phones: 18-27 m and 82 m).
- Now (src/city/trees.ts) both are drawn between N0..N1 and M0..M1 and the shader times it by the distance to `eye` (set every frame in City.update): leaves grow in one by one, then the old ones go; pictures come and go in tufts, also at the far end. Trees are chosen in the very frame the view has moved. Bushes (dressing.ts, Plants) grow the same way; `reach` keeps them inside the budget.
- Check: `tools/pops.sh <port> <query> "x,z,lookx,lookz" <out>` glides 72 m and counts peaks in the picture change. Phone 6-7 before, 0 now; desktop 1 before, 0 now.
- Minimap (src/ui/radar.ts `ahead`): metres ahead = 150 + 5 v on phones, 230 + 5.8 v elsewhere; out quickly, in slowly; a tap still shows 2.6 times as much.

## Campus grounds, second round (12-23, online)
- tools/city/campus_things.py (osm + lidar) -> street_facts/things_campus.json -> dressing.py: 121 flights of steps (734 steps; number and handrails as tagged, width measured from lidar and photo, kept off the lawns), 588 bicycle stands (kind and number as tagged; a third to a fifth taken, invented), 92 tables in mapped outdoor seating, 18 map boards and signposts (their look is not known: plain). It also turns the benches in public/city/scene.json to their walk. After a new bake: run campus_things.py, then dressing.py.
- Cars still drive over steps as over a slope. 85 mapped flights lie where the drawn ground is level: not drawn.

## Look, after "现在游戏看着还不如ps3游戏真实" (user, 12-23, online)
- Ambient occlusion: src/render/ambient.ts (half size, depth only; strength 2.3, radius 1.8 m; `?ao=0` leaves it out). The garage draws with renderPlain and has none: its picture is the same as before.
- Trees (tools/city/trees.py): the leaf spray is 150 small twigs with daylight between them (was 46 big ones, a clump that read as one huge leaf), twice the cards at a smaller size; bark is long furrows (noise); colours less pure yellow, more green. `facing()` in trees.ts: a leaf is lit on the side that is seen, else crowns against the sun had white rims.
- Day light (moods.ts): sun less orange, less haze and air, less bounce, more contrast.
- Ground: sealed cracks fewer and lighter; `gGraze` lowers specularF90 on lawns, which glared white against a low sun.
- Cost against the release before (tools/ftime.sh, this PC): about +1 ms at 1920x1080, +0.4 ms at the phone's size; phone memory peak 342 MB (was 341). Pictures of what a player sees: tools/drive.sh.
- Building materials: see the next section.
- iPhone 15 (user, 12-23): Chrome ran well, Safari lost the GPU; after closing the apps in the background it ran ("iphone清了后台就没事了"): the phone's total memory. The loss screen says so.

## Building materials, started at the user's word "开始做" (12-23)
- src/render/relief.ts: SHADE (sun kept away by the wall's own relief), CAVE (sky light that does not reach a recess), GLASS (a pane mirroring the street), `across()` (the mirrored street: made-up houses, trees, hedge and road 26 m away, fixed in the world; it is NOT the real street opposite), `pane()` (glass reflectance through three's metal model). lighting.ts reads them; only materials with `userData.panes` carry the mirror code.
- facade.ts (plain houses) and landmarks/material.ts: window depth with true sun shadow, frames, lintels and sills, tilted joints, roof coping, soot below the roof edge, control joints and panel tones on concrete and plaster, splash dirt at the foot, small wares on shop shelves.
- REACH: full mirror to 90 m on the phone, 400 m on the desktop, faded out over the last third; the phone has one step of noise in the mirrored trees.
- Cost against the release before (tools/ftime.sh, this PC, three to four spots each): phone size 4.3 ms both, desktop 5.2 ms both; phone memory peak 342 MB, as before. Compare released builds only: the live source on 5180 measured slower (about 6 ms). Not tested on a real iPhone.
- Page.captureScreenshot hangs at (-700, 392) at the phone's size, old and new build alike; the game itself runs there (451 frames in 6 s). ftime.sh takes no picture any more. When a picture is not written the OLD file stays: look at the file time.
- Still weak: brick stripes on some landmark piers (box side with stretched courses, there before), noisy siding, plain houses are simple blocks.
- Controls panel: a tab "操作", folded by default (user, 12-23), that opens and folds (K, R3, click); the choice is kept in localStorage `getaway.tipsOpen`; not shown with touch controls.
