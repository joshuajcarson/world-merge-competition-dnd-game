---
name: roll20-map-drawer
description: Draw a D&D battlemap directly in Roll20 with its own drawing objects (paths and text), from an encounter node's Situation and Environment, instead of generating or uploading an image. Saves the map as a re-runnable script in tools/roll20/drawn/, checks it offline, runs it in the Roll20 editor through Claude in Chrome, and labels every hazard on the GM layer. Use when the user wants a battlemap, a fight map, a grid map or a map page for an encounter node in Roll20, wants a map "drawn in Roll20", or wants an existing drawn map changed or redrawn.
---

# Roll20 Map Drawer

A drawn map is a JavaScript file of shapes in grid units. It runs in the Roll20 editor and
draws onto a page with the same path and text objects as Roll20's Draw and Text tools. Unlike a
generated image, it contains exactly what the node calls for: every cauldron, ravine, rope
and moonwell the Environment section names is where the fight needs it, labelled with its
mechanic. A redraw is one call. Proven 2026-12-06 on The Holdout's four fight maps
(`tools/roll20/drawn/the-holdout__node-{b,c,e,f}.js`).

The pieces:

- `tools/roll20/draw_helpers.js`: the helpers (`window.__d`) and the shared palette `__d.C`.
- `tools/roll20/drawn/<encounter>__<node-label>.js`: one script per map. Start from
  `assets/map-template.js`.
- `tools/roll20/check_drawn.js`: runs scripts against a mock Roll20 offline.

## Procedure

### 1. Read the node

Read the node's **Situation**, **Approaches**, **Environment**, **Composition** and
**Exit** in the encounter file. List:

- **Features.** Every object an Approach or Environment line names. Each one must be on
  the map and get a GM label carrying its mechanic (DC, damage, save, range).
- **Entrances and exits.** Where the party arrives from (the previous node) and where
  reinforcements come in (doors, moonwells, spawn points per round).
- **Headcount.** The largest number of creatures on the map at once: party plus allies plus
  every wave still standing. Leave open floor for them; a fight with 20 tokens needs lanes,
  not a room packed with furniture.

Don't invent features the node doesn't have. If the map needs something the node lacks
(a door for a wave to come through), add it and tell the user.

### 2. Plan the layout

- The page is 33x23 squares (the DM's size since 2026-12-05). Encounters built before then
  (the `LEGACY` set in `tools/roll20/build_maps.py`) are 22x15; pass
  `{width: 22, height: 15}` to `__d.page`.
- Put the party's entrance on one edge and the main objective on the far side, so the fight
  has distance to cross. Spread the environmental options so each part of the map has one.
- Write the plan as the script's header comment: a line on each area and where it sits.

### 3. Write the script

Copy `assets/map-template.js` to `tools/roll20/drawn/<encounter>__<node-label>.js`
(labels as in the encounter's image files: `node-c`). Draw in this order; later objects
draw on top:

1. Ground (one rect over the whole page), then floors and paths.
2. Texture: seeded random flagstones, plank lines, scrub. Use `__d.rng(seed)` so a redraw
   comes out identical.
3. Furniture and terrain: tables, seating, rocks, ravines, pools.
4. Hazards and objectives, in a colour that stands out: fire `C.fire`, drops `C.void`,
   moonwells and spawn points `C.moon`.
5. Walls, with `wall()`, leaving gaps for doors.
6. Overhead things last: rails, ropes, a hanging bell. A dotted ring means overhead.
7. GM labels, with `label(text, x, y, size)`. Write the mechanic itself (DC 10 Ath, 2d6 fire,
   Dex 12), not just the name. Sizes 16 to 28. Text is centred on (x, y).

Use the palette `__d.C`, so every drawn map in the campaign reads as one set. Add a colour
to the palette in `draw_helpers.js` rather than scattering one-off hex codes.

### 4. Check it offline

```
node tools/roll20/check_drawn.js tools/roll20/drawn/<file>.js
```

It prints `[page, paths, texts]`, or fails on a runtime error or a malformed path. Fix
anything here before going to Roll20.

### 5. Run it in Roll20

Use **Claude in Chrome**: the built-in browser fails Roll20's Cloudflare check. Open the
game's editor as GM.

- Run `python tools/roll20/serve.py` in the background. It serves `tools/roll20/` to the
  Roll20 page on localhost:8765, so the scripts load by `fetch` and don't have to be pasted.
- Once per editor load, in `javascript_tool`:
  `(0,eval)(await (await fetch('http://127.0.0.1:8765/draw_helpers.js')).text())`. It defines
  `window.__d`, which a reload wipes.
- Then run the map script. It uses top-level `await`, so wrap it:
  `await (0,eval)('(async()=>{' + await (await fetch('http://127.0.0.1:8765/drawn/<file>.js')).text() + '\n})()'); __d.count()`.
  Or paste it whole in one call; top-level `await` works in a pasted script.
  `__d.page(name)` makes the page, or reuses it by exact name, and switches the GM view to
  it. `__d.clear()` wipes that page's drawings and texts (not tokens), so a rerun redraws in
  place. The script ends with `__d.count()`, which should match the offline check.
- Name pages `<Encounter> - Node X: <Name> (drawn)`.

### 6. Look at it, then fix it

Zoom out with the **-** button under the zoom slider, right of the canvas; four clicks
from 100% reach 60%, about the whole page. Take a screenshot and check for:

- Props drawn on top of each other (a sandbag on a ladder, a label across a cauldron).
- Features that vanish into the floor because their colour is too close to it.
- Doors and lanes that are blocked.

Fix the script, not the page. Rerun it, and screenshot again. Send the user the final
screenshot (`save_to_disk`, then SendUserFile).

### 7. File it

- **Folder.** Move the page into the session's folder in the Pages drawer. See Roll20
  gotchas below.
- **Encounter file.** Under the node, replace any Battlemap Prompt and image link with:
  `**Battlemap.** Drawn in Roll20 with its drawing tools (33x23 squares), page "<page>".
  GM-layer labels mark each hazard. Redraw with `tools/roll20/drawn/<file>.js`.`
- **Roll20 notes.** Add the page to the encounter's table in `tools/roll20/README.md`,
  under "What's loaded".

## Roll20 gotchas

- **Paths and texts only exist for the active page.** `Campaign.activePage().thepaths`
  is undefined for any other page. Always `await __d.page(...)` first.
- **Wide strokes render thin.** `stroke_width` over about 10 draws as a hairline. Draw
  anything thick (walls, palisades) as a filled shape with `wall()` or `rect()`.
- **Deleting a page breaks the page switcher.** After `page.destroy()`,
  `Campaign.switchPageById` throws `Cannot read properties of undefined (reading
  'container')` until the editor reloads. Reload, then send the helpers again.
- **Folders aren't visible to scripts.** A page's folder is its `path`
  (`",<folderId>,"`); the folder list itself isn't. Make the folder in the Pages drawer
  (the folder button at the top left; rename it with the pencil beside the breadcrumb).
  Drag one page in by hand. Then copy that page's `path` to the rest:
  `p.save({path, placement})`. `placement` sets the order, e.g. 1000 per node.
- **`barrierType: 'none'`** keeps drawings from turning into dynamic-lighting walls. The
  helpers set it on every shape.
- Colours: hex works. Transparency (`rgba`) is untested; avoid it.
