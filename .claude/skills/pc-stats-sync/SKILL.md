---
name: pc-stats-sync
description: Pull the player characters' current stats from the Roll20 game into the repo (tools/sim/pcs/*.json) so the encounter simulator uses them. Exports each PC's 5.5 sheet through Claude in Chrome, rebuilds the combat profiles with tools/sim/pcs.py, and checks them against the open sheets. Use when the user says the PCs levelled up, changed gear or spells, "update the PC stats", "sync the party from Roll20", or before simulating an encounter if the profiles look stale.
---

# PC Stats Sync

`tools/sim/README.md` (section 1) has the details. This skill is the order of work.

## 1. Export

1. Start `python tools/roll20/serve.py` in the background.
2. Open the game in **Claude in Chrome**: `app.roll20.net/campaigns/search`, then World Merge
   Competition, then Launch. The built-in browser fails Roll20's Cloudflare check.
3. If the party changed (a new PC, or a renamed character), edit `PCS` in
   `tools/roll20/export_pcs.js` first. It maps each Roll20 name to its `world/people/<slug>`.
   The game also holds old campaigns' PCs and broken sheets (David's live one is "Gesus Christ 2 (He
   is Risen)", not "Gesus Christ"), so don't pick them by `controlledby`.
4. In `javascript_tool`:
   `(0,eval)(await (await fetch('http://127.0.0.1:8765/export_pcs.js')).text()); await __exportPcs()`.
   Every line should say `204`.

## 2. Rebuild and check

1. `python tools/sim/pcs.py` prints one line per PC.
2. Open each sheet (`Campaign.characters.models.find(c => c.get('name') === NAME).view.showDialog()`)
   and compare its header (HP max, AC, initiative, ability mods) and its Combat tab (Hit/DC and
   damage of the main attack and the spell DC). The sheet is cross-origin, so read it from a
   `zoom` screenshot, not the DOM.
3. Fix a mismatch in `pcs.py` if the rule is general. If it's a quirk of one sheet, add it to
   `tools/sim/pcs/overrides.json` with a `_why`: `mods` (the sheet's own ability modifiers) or
   `attack_dice`. Update `SHEET` in `tools/sim/test_sim.py` to the new HP/AC, then run
   `python tools/sim/test_sim.py`.
4. Tell the user about anything on a sheet that looks like a mistake (an effect switched off,
   gear unequipped), but simulate the sheet as it is.

## 3. Wrap up

- Stop `serve.py`. Close the sheet dialogs and the Chrome tab you opened.
- If the user wants it, re-run the simulator on the next encounter (`encounter-sim` skill).
- Commit `tools/sim/pcs/` and any script changes on the repo's `claude-code` branch workflow.
  The raw dumps in `tools/roll20/pcs/` are gitignored.
