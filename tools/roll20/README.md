# Roll20 prep

Files and helpers for loading encounters into the World Merge Competition Roll20 game.
The statblocks in `world/` and `encounters/` are the source of truth. Everything here
is a mechanical copy, rebuilt by the scripts below.

The game uses the **"D&D Fifth Edition (5E & 5.5E)"** character sheet.

## What's here

| Path | What | Built by |
|---|---|---|
| `maps/` | Encounter images sized for Roll20's 70 px grid. Battlemaps are 1540x1050 (22x15 squares, 5 ft each). Theater-of-the-mind backdrops are 1540 px wide at their own aspect ratio. | `build_maps.py` |
| `tokens/` | Transparent 512x512 token PNGs cut from the portraits. | `build_tokens.py` |
| `npcs/` | One statblock per creature as JSON. Use it as a reference when entering a sheet. | `build_npcs.py` |
| `import_npc.js` | Browser-console importer: one `npcs/*.json` becomes a finished sheet on this game's 5.5 sheet. | written by hand |
| `serve.py` | Serves this folder to the Roll20 page on localhost:8765. Also accepts `POST /pcs/<slug>.json` from `export_pcs.js`. | written by hand |
| `export_pcs.js` | Browser-console exporter: dumps each PC's sheet to `pcs/` (gitignored) for the encounter simulator. See `tools/sim/README.md`. | written by hand |

Run the scripts from the repo root. They need Pillow (`build_maps.py`) and
`opencv-python-headless` + `numpy` (`build_tokens.py`). `build_npcs.py` uses only the
standard library.

```
python tools/roll20/build_maps.py
python tools/roll20/build_tokens.py
python tools/roll20/build_npcs.py
```

- **`build_maps.py`** resizes every `assets/images/encounters/*/*.png`. Images listed
  in its `BACKDROPS` set keep their aspect ratio. Everything else is stretched less
  than 1% to fit 22x15 squares. When you add a new backdrop, add it to `BACKDROPS`.
- **`build_tokens.py`** builds the creatures listed in `SOURCES` (or only the names
  given as arguments: `build_tokens.py moon-elf-hunter the-head-chef`). It cuts each
  creature out with OpenCV GrabCut, which works on flat or gradient backgrounds. If a
  portrait has a busy background or a floor shadow, add it to `CIRCLE` to get a round
  bust token instead. Check every token by eye.
- **`build_npcs.py`** holds the statblocks as Python dicts. Edit them there when the
  markdown changes. The JSON follows the format of
  [ByteBard97/roll20-5e-npc-json-importer](https://github.com/ByteBard97/roll20-5e-npc-json-importer),
  but that Mod importer writes the classic sheet's flat attributes (`npc_ac`,
  `repeating_npcaction_*`), and this game uses the 5.5 sheet (`dnd2024byroll20`), which
  keeps an NPC in one JSON attribute. So it can't be used here. `import_npc.js` reads the
  same JSON and writes the 5.5 sheet instead.

## Working in Roll20

Use **Claude in Chrome**. The built-in desktop browser pane fails Roll20's Cloudflare
check. Launch the game from `app.roll20.net/campaigns/search`.

### Pages

- Open the Pages drawer with the small briefcase button at the top of the canvas, left
  of the zoom bar.
- **Create Page > Upload Background** builds a page straight from an image (page name,
  folder, image). There's no Art Library drag and no manual fit.
- Battlemaps: 33 x 23 units at 70 px, grid on (22 x 15 for encounters built before
  2026-12-05). The grid may not match an uploaded image exactly, so align it by eye in
  Page Settings.
- **Drawn battlemaps** (the default for fight nodes since 2026-12-06) don't upload
  anything: a script in `drawn/` draws the map with Roll20's own paths and texts. See the
  `roll20-map-drawer` skill, `draw_helpers.js` and `check_drawn.js`.
- Backdrops: grid off. From the console:
  `Campaign.pages.models.find(p => p.get('name') === NAME).save({showgrid:false})`.
- Untick "Take me to the map layer" to skip the layer tour. The GM view jumps to the
  new page, but the players' ribbon stays where it is.

**Uploading files by script.** Roll20 adds the dialog's `input[type=file]` only after
the dialog opens, and there are several inputs that `find` can't tell apart. Before you
call `file_upload`, tag the right one with JS (each call allows 10 MB):

```js
[...document.querySelectorAll('input[type=file]')].filter(x => x.accept.includes('uvtt')).pop()
  .setAttribute('aria-label', 'BGUPLOAD')
```

- An `accept` containing `uvtt` is the page background input.
- `image/*, video/*` alone is Art Library > Upload.
- `audio` is the jukebox.

Re-tag for every dialog. Don't guess refs: a wrong ref uploads to the wrong place.

### Characters and statblocks

**Use `import_npc.js` (since 2026-12-06).** It turns a `npcs/*.json` file into a
finished sheet in a few seconds, with no form clicks:

1. Run `python tools/roll20/serve.py`, which serves this folder on port 8765 with the
   CORS headers the Roll20 page needs to `fetch` from it. A plain
   `python -m http.server` doesn't send them.
2. In the editor (`javascript_tool`):
   `(0,eval)(await (await fetch('http://127.0.0.1:8765/import_npc.js')).text())`, then
   `await __importNpc(await (await fetch('http://127.0.0.1:8765/npcs/<slug>.json')).json())`.
   It updates a character with the same name or creates a new one.
3. `javascript_tool` gives up after 45 s, so for many NPCs run the loop as a background
   promise and poll it (`window.__job = (async () => {...})()`).
4. Upload the avatar and token (next section). Then call `__tokenBars(name, squares, ac, hp)`.

How it works: the 5.5 sheet stores an NPC as five attributes. Everything that matters is
in `store`, a JSON object whose `integrants` hold abilities, AC, HP, features, attacks,
damage and proficiencies. `c.attribs.fetch(c.attribs)` loads the attributes without
opening the sheet. The importer clones the template NPC (Gemified Thrall), strips its
content, and writes the statblock in. It follows the sheet rules below on its own: save
actions become Attack Saves, and `dmg2` becomes a second Damage entry. The JSON has no
place for a melee attack's reach when it is not in `distance`, and extra speeds (fly,
climb) haven't been tested yet.

Sheet rules the importer follows, and that apply to any sheet edited by hand:

- **Any action phrased as "DC X [Ability] save" is an Attack with Attack Type
  "Attack Save"**, with the save ability and DC filled in. That makes Roll20 roll the
  save and print the right chat text. Any other type leaves it as plain text.
- **A second damage type on one attack** is a second Damage entry under that Attack. The
  form shows the extra-damage control only after Sheet Settings > layout is set to
  "Standard".
- To add an NPC: add its statblock to `build_npcs.py`, run it, then import. Fix
  mistakes in `build_npcs.py` and import again. The import updates the existing
  character in place.

If you have to use the form:

- Fields are plain inputs.
- The first click after a window opens is swallowed, so click twice.
- **Never press Tab.** Focus lands on an Add button, and typed spaces create empty rows.
- Proficiency is the circle under PROF.
- The stat-block view gets the proficiency bonus from CR.

### Avatars and tokens

Only Claude in Chrome's `file_upload` can fill a file input, and it needs a `find` ref.
`import_npc.js` has helpers that do everything around that. For each NPC:

1. Open its sheet (`c.view.showDialog()`, or `__saveEdit` opens the next one). Click the
   **pencil** in the sheet header (find "pencil button in NAME sheet header").
2. `await __tagEdit(NAME, 'UP', 2)`, find "UP0 file input", and `file_upload` the
   portrait (`assets/images/npcs/<slug>.png`).
3. `await __tagEdit(NAME, 'TK', 1)` waits for the portrait to land. Find "TK0 file
   input" and `file_upload` the token (`tools/roll20/tokens/<slug>.png`).
4. `await __saveEdit(NAME, squares, AC, HP, NEXT_NAME)` saves the dialog, sets the token
   bars, and opens the next sheet.

Steps 2–4 fit in a `browser_batch` each. The ten Holdout NPCs took about 30 calls.

`__tokenBars` (which `__saveEdit` calls) sets bars, nameplate and size by writing the default-token blob. It's faster than the
Token Settings dialog. `c.save()` does **not** persist it, but `c.updateBlobs()` does:

```js
t = JSON.parse(c._blobcache.defaulttoken);
Object.assign(t, {width: 70*n, height: 70*n, showname: true,
  bar2_link: 'ac', bar3_link: 'hp', bar2_value: AC, bar3_value: HP, bar3_max: HP,
  showplayers_bar2: true, showplayers_bar3: true, playersedit_bar2: true, playersedit_bar3: true});
c.updateBlobs({defaulttoken: JSON.stringify(t)});
```

The sheet doesn't expose `ac` and `hp` through `c.attribs`, so pass the numbers in
yourself. The settings above match the existing tokens, which show players the exact
HP. For GM-only HP, set `showplayers_bar3` and `playersedit_bar3` to `false`.

Token sizes: Small and Medium 1x1 (70 px), Large 2x2, Huge 3x3.

## What's loaded

### Act Two and Sessions 8-9

Known to be built in the journal, by hand:

- The Alpha (Aether wolf).
- Session 9's mobs: Aether Hornback, Hornback Bull, Swan Cultist and Vainhusk.

To build a new mob by hand, duplicate a finished one so the sheet layout carries over:
pencil beside the name, then **Duplicate**. Untick the Alpha's WIS save proficiency on
the copy. Removing and re-uploading the token resets its bars.

`tokens/` and `npcs/` also cover the Hush Concord (Obby, Flue, skirmisher, Gale Organ),
the Sextonbacks (Deacon, Verger), Dale, Renee and Gary, and the Blood Bowl faction
leaders. Nothing records whether those were entered in Roll20. Token sizes for them:
skirmisher, Obby and Flue 1x1; Verger 2x2; Deacon and the Sextonback 3x3.

### The Underspill (Session 11)

Source: `encounters/the-underspill.md`. All of it is in the journal folder
"Session 11 - Underspill". **Nothing has been played yet.**

| Node | Page | Image | Creatures |
|---|---|---|---|
| A The Blue Sump | backdrop, no grid | `maps/the-underspill__node-a.png` | none (the Drums are a hazard) |
| B The Rising Water | backdrop, no grid | `maps/the-underspill__node-b.png` | none |
| E Gemlit Crossroads | 22x15 grid | `maps/the-underspill__node-e.png` | 5 Gemified Thralls; Bar-Bar Brute pair at Drums 4+ |
| I The Gem Works | 22x15 grid | `maps/the-underspill__node-i.png` | 2-3 Gem Works Duergar + a Hammerer, or 2 Brutes; Big Bar-Bar at Drums 7+ |
| J Bar-Bar's Reach | backdrop, no grid | `maps/the-underspill__node-j.png` | Big Bar-Bar; +2 Brutes at Drums 8 |

Nodes C, D, F, G and H have no image. Run them as theater of the mind.

Characters with full sheets, avatars and tokens:

| Character | Token | Notes |
|---|---|---|
| Gemified Thrall | 1x1, round bust | Fist has the second damage die (1d4 piercing). |
| Gem Works Duergar | 1x1, round bust | Standard MM Duergar. Enlarge and Invisibility are text only. |
| Bar-Bar Brute | 1x1, cutout | Glaive reach 15 ft. Won't Stay Down (1/Day) is manual. |
| Big Bar-Bar, War-Chief | 2x2, round bust | Reach 20 ft. Sweep is an Attack Save (Dex DC 15). Won't Stay Down (2/Day), Legendary Resistance, BAR! BAR!, Can't Outrun Me and the Hunt Clock are manual. |

Still open:

- Thrall **Shatterburst** (a Dex save when it drops to 0 HP) is plain text.
- The Duergar **Hammerer** and **Stone Guard** officers aren't built. Pull them from
  the compendium or a book.
- Delete the leftover blank `(MAP PENDING)` pages and the duplicate Node A and Node B
  images in the Art Library.
- No token has been dragged onto a page yet. Check bar values on a freshly dropped
  token and Big Bar-Bar's 2x2 footprint.

### Open Season (Session 12)

Source: `encounters/open-season.md`. All of it is in the journal folder
"Session 12 - Open Season". **Nothing has been played yet.**

| Node | Page | Image | Creatures |
|---|---|---|---|
| A The Recall | backdrop, no grid | `maps/open-season__node-a.png` | none (Ironquill, dented plate, is in the art) |
| B Muster | backdrop, no grid | `maps/open-season__node-b.png` | none |
| C The Commune Outside | backdrop, no grid | `maps/open-season__node-c.png` | 2-3 Aether Coyotes |
| D The Rat Runs | backdrop, no grid | `maps/open-season__node-d.png` | 2 Aether Coyotes (Ironquill in the art) |
| E Sears, Again | backdrop, no grid, page "Node E: Sears, Again (backdrop)" | `maps/open-season__node-e.png` | 2 Aether Coyotes |
| F Moonmaw Comes In | backdrop, no grid | `maps/open-season__node-f.png` | none |
| G The Fountain Court | 22x15 grid | `maps/open-season__the-fountain-court.png` | Moonmaw + every coyote still loose |

There is also a DM-made page "Open Season - Node E - Sears, Again" (22x15 grid) for a
gridded Sears fight.

| Character | Token | Notes |
|---|---|---|
| Aether Coyote | 2x2, cutout | Bite grapple is text. Static Skip is a Bonus Action. |
| Moonmaw, Coyote Alpha | 3x3, cutout | Bite has the second damage die (1d6 force). Laughing Howl (Wis 13) and Moon Rattle (Con 13, 3d6 force, filed under Reactions) are Attack Saves. |

Still open:

- No token has been dragged onto the page yet. Check bar values and footprints on a
  freshly dropped token.
- Militia, Ironquill, Bettany Cole and Carol have no sheets; the encounter runs them as
  narration (see Militia Help in its Combat Notes).

### The Holdout (Session 13)

Source: `encounters/the-holdout.md`. All of it is in the page folder
"Session 13 - The Holdout", in node order. **Nothing has been played yet.**

| Node | Page | Image or script |
|---|---|---|
| A The Door | backdrop, no grid | `maps/the-holdout__node-a.png` |
| B The Picket | 33x23 grid, drawn | `drawn/the-holdout__node-b.js` |
| C The Larder | 33x23 grid, drawn | `drawn/the-holdout__node-c.js` |
| The Hunger Bell | backdrop, no grid | `maps/the-holdout__hunger-bell.png` |
| D The Drill Yard | backdrop, no grid | `maps/the-holdout__node-d.png` |
| E The Moon Tower | 33x23 grid, drawn | `drawn/the-holdout__node-e.js` |
| F The Booth and the Moon Throne | 33x23 grid, drawn | `drawn/the-holdout__node-f.js` |
| Ending: First Completion | backdrop, no grid | `maps/the-holdout__ending.png` |

Still open:

- Characters: Shadow Fae Picket and Lantern-Bearer, Moon Elf Hunter, Netter and Butcher,
  the Head Chef, and the defectors Vashti, Sorrel, Pell and Ilvara. All ten were imported
  with `import_npc.js`, with avatar, token and AC/HP bars, and all tokens are 1x1. They are
  not in a journal folder yet.
