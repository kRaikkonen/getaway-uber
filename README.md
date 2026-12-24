# GETAWAY UBER

A getaway driving game in the browser: the real Salt Lake City, from downtown to the University of Utah. Take rides, pull heists, lose the police, get out through a garage. three.js with WebGPU, for a desktop browser and for phones.

## Start

Needs Node 24 and a browser with WebGPU (Chrome, Edge, or Safari 26).

```
npm install
npm run dev
```

Then open http://127.0.0.1:5180. `?lang=zh` or `?lang=en` picks the language, `?lite` shows what a phone gets.

## Before you hand something in

```
npx tsc --noEmit -p .
node --no-warnings --test --experimental-transform-types "src/**/*.test.ts"
```

Both must pass. Work on a branch of your own and open a pull request.

## Where things are

| Folder | What |
|---|---|
| `src/game` | the rules: runs, heists, police, money, garage. Pay, police strength and prices are all in `data.ts` |
| `src/vehicle`, `src/input` | driving, damage, cockpit; keyboard, gamepad, touch |
| `src/city`, `src/render` | drawing the city, light, rain |
| `dev/edit.html`, `public/city/edits.json` | **the map editor** and what is changed with it: see [docs/MAP_EDITOR.md](docs/MAP_EDITOR.md) (English and Chinese) |
| `src/ui` | menus and what stands on the screen while driving |
| `src/core/en.ts` | the English texts |
| `public` | cars, city, trees, pictures, sounds |
| `tools/city`, `tools/landmarks` | Python that makes the city and the building models |
| `docs` | design (`GDD.md`), structure (`ARCHITECTURE.md`), where the work stands (`RESUME.md`) |

## Good to know

- Texts are written in Chinese inside `T('…')`; the English goes into `src/core/en.ts`. A new text needs both.
- Making the city again needs several GB of survey data that is not in this repository. The finished city in `public/city` is all the game needs.
- Never commit `.env.local` or `.invite_code`.
- Do not use Google imagery as a source for models.
- Map data © OpenStreetMap contributors (ODbL), lidar UGRC (CC BY 4.0), aerial photos USGS / NAIP. The rest is in `public/city/credits.json`.
