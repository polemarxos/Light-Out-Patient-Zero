# Lights Out: Patient Zero

A pandemic strategy game with a horror mood, for Android and Windows. English and Greek.

> **Beta.** The game is still being tested. **Every update erases your progress** (open strains, legacy, achievements, best scores, unfinished game) until the beta ends. Language and sound settings stay.

Downloads: [Releases](../../releases/latest)

| Folder | What it is |
|---|---|
| `web/` | The game: `sim.js` rules, `strains.js` traits, `perks.js` the 50 perks and their sources, `extra.js` history, guide and Patient Zero, `data.js` texts and numbers, `game.js` drawing, menus and sound |
| `android/` | Android shell (WebView) |
| `desktop/` | Windows shell (Electron) |
| `tools/` | Tests and helpers |

**Release:** change `version.txt`, `VERSION` in `web/game.js` and the version in `desktop/package.json`, write `docs/notes-<version>.md`, add an entry to `changelog.json` (Agora shows it), push to `main`. While `BETA` in `web/game.js` is true, every new version wipes the saves once and tells the player; set it to false when the beta ends. A push to `preview` builds and tests without releasing. Android signing needs the secrets `ANDROID_KEYSTORE_BASE64` and `ANDROID_KEYSTORE_PASS`.

## Credits
- Pictures of the Earth: NASA Earth Observatory (Black Marble 2016, Blue Marble) and NASA GIBS (clouds)
- Relief: Terrain Tiles on AWS (Mapzen; includes data from SRTM, GMTED2010, ETOPO1 and others)
- Roads: Natural Earth. Country shapes: world-atlas
- Font: Commissioner, SIL Open Font License
- Voice: Kokoro (Apache 2.0). "Ring Around the Rosie" is a traditional tune, arranged for this game
- Pathogens, icons and sounds were made for this game

This is a work of fiction. The biology is based on published sources, listed in the game's encyclopaedia; the numbers are made up for play.
