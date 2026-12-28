# Lights Out: Patient Zero

A pandemic strategy game with a horror mood, for Android and Windows. English and Greek.

> Updates keep your progress. The Android APK and the Windows game find new versions by themselves.

Downloads: [Releases](../../releases/latest)

Guide to Brutal: [English](docs/BRUTAL-GUIDE.md), [Ελληνικά](docs/BRUTAL-GUIDE.el.md)

| Folder | What it is |
|---|---|
| `web/` | The game: `sim.js` rules, `strains.js` traits, `perks.js` the 51 perks and their sources, `extra.js` history, guide and Patient Zero, `data.js` texts and numbers, `game.js` drawing, menus and sound |
| `android/` | Android shell (WebView) |
| `desktop/` | Windows shell (Electron) |
| `tools/` | Tests and helpers |

**Release:** change `version.txt`, `VERSION` in `web/game.js` and the version in `desktop/package.json`, write `docs/notes-<version>.md`, add an entry to `changelog.json` (Agora shows it), push to `main`. Saves are never wiped: a new version must open the saves of 1.1.1 and later. The game updates itself: `android/.../Updater.java` (not in the Google Play build) and `desktop/update.js`; `tools/update-test.*` try it on every push. A push to `preview` builds and tests without releasing. Android signing needs the secrets `ANDROID_KEYSTORE_BASE64` and `ANDROID_KEYSTORE_PASS`.

## Credits
- Pictures of the Earth: NASA Earth Observatory (Black Marble 2016, Blue Marble) and NASA GIBS (clouds)
- Relief: Terrain Tiles on AWS (Mapzen; includes data from SRTM, GMTED2010, ETOPO1 and others)
- Close-up pictures: [Sentinel-2 cloudless](https://s2maps.eu) by [EOX IT Services GmbH](https://eox.at) (contains modified Copernicus Sentinel data 2016 & 2017), CC BY 4.0
- Airports: [OurAirports](https://ourairports.com/data/) (public domain). Sea lanes: worked out for this game on a water grid made from Natural Earth
- Roads, rivers, borders: Natural Earth. Country shapes: world-atlas
- Cities: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL, through [OpenMapTiles](https://openmaptiles.org/) and [OpenFreeMap](https://openfreemap.org/). The city files in `web/a/city` are a derived database under the same licence. In cities with few houses on the map, some houses are invented along the real streets
- Font: Commissioner, SIL Open Font License
- Voice: Kokoro (Apache 2.0). "Ring Around the Rosie" is a traditional tune, arranged for this game
- Pathogens, icons and sounds were made for this game

This is a work of fiction. The biology is based on published sources, listed in the game's encyclopaedia; the numbers are made up for play.

## Cloud save

The server is in `server/`. The game reaches the server only with a key that is put in while it is built, from the repo secret `CLOUD_KEY`. The key is not in the repo: a copy or a fork has no cloud save, and the server does not answer it. Saves are sealed on the device with the player's password.
