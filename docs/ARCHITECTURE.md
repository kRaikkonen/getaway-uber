# GETAWAY UBER — how the parts fit (read this first)

Game design: `docs/GDD.md` and `docs/ONESHOT_PROMPT.md` (both binding; where they differ from this file on *structure*, this file wins; on
*gameplay numbers*, they win). A new game in `D:/rally/Getaway`: three.js r187 `three/webgpu` + TSL, TypeScript, Vite, port 5180.
All player-facing text in **Chinese**. Target: iPhone 15 Safari landscape 852x393, 60 fps, ≤100 draw calls, no three.js lights but the lead's
(the prompt's rule); desktop 1440x900 looks better still.

`ref/rally_src` = source of our earlier rally game (READ ONLY quarry: copy what you need into your own folder and adapt; never import from ref).
`ref/prototype2d` = a finished 2D prototype of this game's rules (logic quarry; its cars differ from ours, the GDD's table wins).
**Never touch `D:/rally/RallyWeb`** (another session works there) or anything outside `D:/rally/Getaway`.

## Look (why this is not the rally game again)
The rally game imitated a Unity URP project. This one has its own picture: a real American city, photographed. Late sun raking down wide streets; at
night wet asphalt mirroring sodium lamps, neon and strobing red-blue. Nothing plastic, nothing cartoonish, no visible tiling, no flat boxes, no
"tech demo" saturated colours. Light is physically plausible linear HDR; albedos are real (asphalt 0.05-0.09, concrete 0.25-0.4, brick 0.12-0.25,
never above 0.8). Detail at three scales on every surface: silhouette, 10 cm-1 m structure, texture grain. Imperfection everywhere: stains, patches,
cracks, faded paint, blinds half down.

Lighting comes to every lit material by itself (`src/render/lighting.ts`, lead): sun with **baked city shadows** (from the building height field) plus
one 1024 map round the player for cars, trees, props; sky light dimmed by a baked **street-canyon visibility** field; a city-wide **lamp map**
(every street lamp and shop front splatted into a 2 m texture); a **frame light map** round the player where headlights and police strobes are
drawn each frame via `light()` in `src/render/kit.ts`. So: plain `MeshStandardNodeMaterial` / `MeshPhysicalNodeMaterial`, no lights of your own,
emissive only on the lamp / LED / window itself. Ground materials call `reflective(m, amount)`; wet roughness and darkening of the ground are the
ground material's own business (use `U.wet`), rain and reflections are the lead's.

## Conventions
World: metres, +x east, +y up, -z north; heading h: forward = (sin h, 0, -cos h). Origin = lat 40.7642, lon -111.8700 (as `slc_data.js`, whose
y is north: z = -y). y = 0 is an arbitrary base below the city, written in `public/city/city.json`. `src/core/types.ts` is the contract: do not
edit it; if it lacks something, extend with your own exported type in your folder and tell the lead in your report.
Hot loops allocate nothing. Everything that repeats is instanced or merged. No `Math.random` in the simulation: use `Rng` (core/math).
Quality via `by(lite, high, ultra)` from core/quality. Comments short, in English, only where the code cannot say it.

## Who owns what (write only in your own folders)
| | folders | delivers |
|---|---|---|
| Lead | `src/core`, `src/render`, `src/main.ts`, `index.html` | renderer, sky, light fields, wet reflections, weather, post, integration |
| City | `src/city`, `tools/city`, `public/city`, `dev/city.html` | baked real Salt Lake City, `CityQuery`, the city's meshes and materials, trees, props, mountains, points of interest |
| Vehicle | `src/vehicle`, `tools/vehicle`, `public/vehicle`, `dev/car.html` | player physics, all car visuals and LODs, lamps, tyre marks, smoke, sparks, chase camera |
| Game | `src/game`, `dev/game.html` | rules, economy, survival, jobs, loot, police / traffic / rival AI, race, save; headless and tested in Node |
| UI | `src/ui`, `src/input`, `src/audio`, `dev/ui.html` | HUD, garage, touch and keys, radar, banners, all sound |

## Testing
The dev server runs already on http://127.0.0.1:5180 (do not start another, do not kill it; if it is down, run `npx vite` in the background from the project
folder). Do NOT use the browser-pane tools: they are shared and get hidden. Use
`node tools/shot.mjs <url> --size 852x393 --dpr 2 [--touch] --do 'js' --out shots/<area>_x.png` (headless Edge with real WebGPU; see its header).
Your page sets `window.__ready = true` when loaded. Look at your screenshots with the Read tool and keep improving until they are good: the
picture is judged, not the code. `npx tsc --noEmit` must be clean for your files before you report. Never commit, never download, never install packages, never upload.
Python: `D:/rally/geo/.venv/Scripts/python.exe` (numpy, scipy, shapely, pyproj, rasterio, PIL); `D:/code2sg/.venv_ol/Scripts/python.exe` (torch CUDA, numpy, PIL).
Mesh simplification: `node_modules/three/examples/jsm/libs/meshopt_simplifier.module.js` in Node.
Other people work in the same folder at the same time: only your own files; if somebody else's file fails to compile, ignore it.

## Module entry points (exact names; main.ts calls these)
```ts
// src/city/city.ts
class City { static load(onProgress:(p:number,text:string)=>void): Promise<City>; readonly query: CityQuery; readonly root: THREE.Group;
  update(dt:number, camera:THREE.PerspectiveCamera, focus:V3): void; setBreakers(b: BreakerState[]): void; setRoadblocks(b: Roadblock[]): void }
// src/city/cityQuery.ts  (no three import: runs in Node)
class CityData implements CityQuery { constructor(json:any, bin:ArrayBuffer) }   // loadCityData(): fetches both
// src/vehicle/playerCar.ts
class PlayerCar implements PlayerVehicle { constructor(city: CityQuery) }
// src/vehicle/carsView.ts
class CarsView { static load(scene:THREE.Scene, city:CityQuery, onProgress): Promise<CarsView>; setPlayer(m:CarModel,paint:number,livery:string): Promise<void>;
  update(dt:number, player:PlayerVehicle, cars:CarBody[], camera:THREE.Camera, night:number): void; show(on:boolean): void }
// src/vehicle/chaseCam.ts
class ChaseCam { constructor(cam:THREE.PerspectiveCamera, city:CityQuery); mode:0|1|2; next():void; snap():void; kick(amount:number):void; update(dt:number, p:PlayerVehicle, nitro:boolean):void }
// src/vehicle/fx.ts
class Fx { constructor(scene:THREE.Scene, city:CityQuery); update(dt:number, player:PlayerVehicle, cars:CarBody[], camera:THREE.Camera, smokes:SmokeCloud[]): void; sparks(x,y,z,force):void }
// src/game/game.ts
class Game { constructor(city:CityQuery, player:PlayerVehicle, storage?:Pick<Storage,'getItem'|'setItem'|'removeItem'>); readonly view:GameView; readonly events:Bus<GameEvents>;
  cmd(c:Command):CommandResult; mods():VehicleMods; update(dt:number, c:Controls):void; specs: CarSpecRow[] }
// main loop: input.read() -> player.step(dt, controls, game.mods()) -> game.update(dt, controls) (AI, collisions of all cars incl. the player with cars and city) -> views
// src/ui/ui.ts
class Ui { constructor(root:HTMLElement, game: Pick<Game,'view'|'events'|'cmd'|'specs'>, city:CityQuery, input:Input); update(dt:number, camera:{project(x,y,z):[number,number,boolean]}):void }
// src/input/input.ts
class Input { constructor(root:HTMLElement); readonly controls:Controls; read(dt:number, playing:boolean):Controls; endFrame():void }
// src/audio/audio.ts
class Sound { constructor(events:Bus<GameEvents>); setCar(m:CarModel):void; update(dt:number, view:GameView, playing:boolean, rain:number, camera:V3):void; setMuted(b:boolean):void; ui(kind:'tap'|'buy'|'deny'|'equip'):void }
```

## City data files (City writes, Lead's lighting and others read)
`public/city/city.json`: `{ base (elevation of y=0), bounds:{x0,z0,x1,z1}, fields:{x0,z0,w2,h2 (2 m grid), w1,h1 (1 m grid)}, graph, pois, lamps, ... }`; geometry and grids in `.bin` files.
- `ground.r16` uint16 LE, 2 m grid (w2 x h2, row 0 = z0 the north edge, x rising): ground height in cm above y=0.
- `roofs.r16` uint16 LE, 1 m grid (w1 x h1): the absolute top of the building there in cm above y=0 (ground height where none), anti-aliased edges not needed.
- `skyvis.png` RGBA8, 2 m grid: the cosine-weighted share of sky seen (0..255) by an upward-facing point at 1, 7, 18, 45 m above the ground, from `roofs`, at least 32 directions out to 250 m, smoothed a little; inside buildings: spread from outside.
- `lamps.json`: `[{x,y,z,r,g,b,i,reach,k}]` every fixed light: k 'street' | 'shop' | 'sign' | 'poi' | 'traffic'; colour linear, i = illuminance scale (street pool under the lamp = 1), reach metres.
The field origin is the pixel centre of (0,0) = (x0 + 1, z0 + 1) for 2 m, (x0 + 0.5, z0 + 0.5) for 1 m.
