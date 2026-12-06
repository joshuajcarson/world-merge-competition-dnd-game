---
name: roll20-npc-loader
description: Put NPCs and monsters into the Roll20 game as finished characters on its D&D 5.5 sheet — statblock, avatar, token and AC/HP bars — by script instead of the sheet form. Adds the statblock to tools/roll20/build_npcs.py, cuts the token with build_tokens.py, imports it with import_npc.js through Claude in Chrome, and uploads the images. Use when the user wants creatures, NPCs, monsters or an encounter's cast "in Roll20", wants character sheets or tokens made, or wants an existing Roll20 NPC's stats fixed.
---

# Roll20 NPC Loader

The game's sheet (`dnd2024byroll20`) keeps an NPC as one JSON attribute. `tools/roll20/import_npc.js`
writes that attribute directly, so a statblock becomes a full sheet in seconds. Proven
2026-12-06 on The Holdout's ten NPCs. `tools/roll20/README.md` ("Characters and
statblocks", "Avatars and tokens") has the details. This skill is the order of work.

## Before you start

- The creature needs a note in `world/npcs/` (or a race in `world/races/`) with a picked
  portrait in `assets/images/`. If it has none, make one first (`campaign-chronicle`, then
  `tools/image-gen/generation-loop.md`).
- Use **Claude in Chrome** for Roll20. The built-in browser fails its Cloudflare check.
  Open the game's editor as GM.

## 1. Statblock

Add the creature to `tools/roll20/build_npcs.py`, the source of truth (the JSON is
generated), and run it: `python tools/roll20/build_npcs.py`.

- Write "DC X Ability saving throw" in an action's `desc` and leave out `attack`. The
  importer makes it an **Attack Save** that rolls the save and parses "N (XdY) type
  damage". Never leave a save as plain text.
- A second damage type on one attack goes in `dmg2`/`type2`. It becomes a second Damage
  entry. Never fold it into the description.
- Reuse the existing helpers (`atk`, `defector`) for variants of a base creature.

## 2. Token

Add `"<slug>": "assets/images/npcs/<slug>.png"` to `SOURCES` in
`tools/roll20/build_tokens.py`, run `python tools/roll20/build_tokens.py <slug> ...`,
and **look at every token**. A busy background or a floor shadow defeats the cut-out. Add
those to `CIRCLE` for a round bust crop, with the centre and radius taken from the
1024 px portrait.

## 3. Import

1. Start `python tools/roll20/serve.py` in the background.
2. In `javascript_tool`:
   `(0,eval)(await (await fetch('http://127.0.0.1:8765/import_npc.js')).text())`, then
   `await __importNpc(await (await fetch('http://127.0.0.1:8765/npcs/<slug>.json')).json())`.
   It updates a character with the same name in place, so fix a mistake in
   `build_npcs.py` and import again.
3. `javascript_tool` gives up at 45 s, which is about six imports. For more, run the
   loop as `window.__job = (async () => {...})()` and poll a `window.__jobLog`.
4. Check the result: `__importNpc(json, {dryRun: true})` lists the attacks, saves and
   actions it made. Open one sheet and take a screenshot.

## 4. Avatar, token and bars

Scripts can't fill file inputs. Claude in Chrome's `file_upload` can, but it needs a
`find` ref. Per NPC, with one `browser_batch` per line:

1. `find` "pencil button in NAME sheet header", then click it. That opens the edit dialog.
2. `await __tagEdit(NAME, 'UP', 2)`, `find` "UP0 file input", then `file_upload` the portrait.
3. `await __tagEdit(NAME, 'TK', 1)`, `find` "TK0 file input", then `file_upload` `tools/roll20/tokens/<slug>.png`.
4. `await __saveEdit(NAME, squares, AC, HP, NEXT_NAME)` saves, sets the bars and opens the next sheet.

Open the first sheet with `Campaign.characters.models.find(c => c.get('name') === NAME).view.showDialog()`. Finish by
reading every NPC's `avatar` and `defaulttoken` (`imgsrc`, `bar2_value`, `bar3_value`)
back from `Campaign.characters`.

## 5. Wrap up

- Stop `serve.py`.
- Add the cast to the encounter's section in `tools/roll20/README.md`.
- Commit the statblock JSON, the tokens and the script changes through the repo's
  `claude-code` branch workflow.
- Leave Journal folders to the DM unless asked. Delete any test character you made only
  after the DM confirms.
