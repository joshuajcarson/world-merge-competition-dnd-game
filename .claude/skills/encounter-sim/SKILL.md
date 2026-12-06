---
name: encounter-sim
description: Check whether an encounter is tuned right by simulating it 1,000+ times against the party's current stats. Translates an encounter file's fights (waves, terrain levers, allies, boss) into a spec in tools/sim/encounters/, runs tools/sim/sim.py, and explains which fights are too hard, too easy or swingy and which bosses fold. Use when the user asks "is this encounter balanced/too hard/too easy", "simulate the fight", "tune this encounter", "will the boss last", or after encounter-weaver drafts combat nodes.
---

# Encounter Sim

`tools/sim/README.md` has the spec format and how the party plays. This skill is the order of
work.

## 1. Party and creatures

- Party profiles live in `tools/sim/pcs/`. If the PCs have levelled up or changed since the
  date in `tools/sim/test_sim.py`'s `SHEET` comment, or the user says so, run
  `pc-stats-sync` first.
- Every foe and ally needs a statblock in `tools/roll20/npcs/<slug>.json`. Missing ones go into
  `tools/roll20/build_npcs.py` (the `roll20-npc-loader` skill's step 1). The importing and
  tokens can wait.

## 2. Write the spec

Write `tools/sim/encounters/<encounter-slug>.yaml`, one fight per combat node, in play order:

- **Waves:** copy each node's Composition exactly. Give each wave the `from` of the source that
  sends it (moonwell, back door) so levers can cancel it.
- **Levers:** for each Environment feature or approach that cancels waves, ends the fight,
  deals area damage or gives surprise. Set `chance` to how often this table would think of it
  (0.4–0.7 if unsure), and `bonus` to the party's likely best check bonus (+4/+5 at level 5).
  Mark it `priority: true` when the party would commit a PC to it (capping a well, ringing the
  bell).
- **Rests:** `rest_before: long` on the first fight. Add short rests only where the encounter
  allows a breather, with a `rest_chance` if it's unclear.
- **skip_chance** for fights the party can talk or sneak past. **flee** for morale rules.
  **boss** for the named boss. **hunted** if foes target allies first.
- Put a comment at the top naming the encounter file, and comment any guess.

## 3. Run and read

```
python tools/sim/sim.py tools/sim/encounters/<slug>.yaml -n 1000 --seed 1 --out tools/sim/reports/<slug>.md
```

Read the report, then tell the user, in this order:

1. The session line: how often the party gets through, and how often there's a TPK.
2. Each fight's **Win (fresh)** against its chain **Win**. A low fresh win means the fight
   itself is too hard. A high fresh win with a low chain win means the session is too long
   without a rest.
3. The flags: deadly, walkover, swingy, boss too easy. For a boss, say who actually deals the
   damage (the "damage to the party" line). A boss that the minions outshine is a design note
   in its own right.
4. What it couldn't model (the report's last section), so the user can discount accordingly.

## 4. Suggest fixes, and prove them

For each problem, try one or two concrete changes in a copy of the spec in the scratchpad
(drop a wave, halve a group, add a short rest, raise a lever's chance), re-run, and report the
before and after numbers. Change the encounter file itself only if the user asks. When it
changes, update the spec to match and save a fresh report.

## Guardrails

- The simulator has no grid and plays a competent, not optimal, party. Present its numbers as
  a guide ("about 40%"), never as a promise.
- Don't change PC stats to make an encounter work. The point is to test it against the party
  as it is.
- Commit the spec and the report with the encounter on the `claude-code` branch workflow.
