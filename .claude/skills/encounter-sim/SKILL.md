---
name: encounter-sim
description: Check whether an encounter is tuned right by simulating it 1,000+ times against the party's current stats. Translates an encounter file's fights (waves, terrain levers, allies, boss) into a spec in tools/sim/encounters/, runs tools/sim/sim.py, and explains which fights are too hard, too easy or swingy and which bosses fold. Use when the user asks "is this encounter balanced/too hard/too easy", "simulate the fight", "tune this encounter", "will the boss last", or after encounter-weaver drafts combat nodes. Also tries fixes side by side (compare.py) and writes mid-session tuning dials into the encounter file (dials.py).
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

## 4. Find the cause, then prove the fixes

1. **Find who deals the damage.** The report's "damage to the party" line names it. In this
   campaign it has usually been a ranged group with many bodies (Moon Elf Hunters), not the boss:
   lots of small attacks, Starving-style advantage on bloodied PCs, and concentration checks.
   Check the creature's statblock and how many of it act in round 1.
2. **Check it isn't the model.** Read the report's "Not modelled" list. If a missing rule clearly
   flatters one side (no disadvantage, a PC's key feature not used), fix the simulator first
   (`sim.py`, with a check in `test_sim.py`), re-run, and say how much it moved. The user corrects
   tactics too ("Mitch would be in melee"): model it, don't argue.
3. **Try two to four small fixes at once** with `tools/sim/compare.py` (README section 4). Write
   the variants file in the scratchpad. Good first candidates: fewer of the damage dealer in the
   opening group, halve a reinforcement wave, a guaranteed short rest, a higher lever chance.
4. **Report a before/after table** (full clear, TPK, each fight's session and fresh win) and
   recommend the smallest change that gets every fight's fresh win near 90% without making the
   finale a walkover. Change the encounter file only if the user asks.

When the user picks a fix:

- Change the encounter file's Composition lines, its XP totals (Hunter 100, Netter 200, Butcher
  700...: the Combat Notes list them), and the sample run's counts. A rest needs a reason in the
  fiction, written into the node.
- Change the spec to match, re-run, and save the report.

## 5. Tuning dials

When the encounter is final (or the user asks), write the dials into the encounter file:

```
python tools/sim/dials.py tools/sim/encounters/<slug>.yaml --out tools/sim/reports/<slug>-dials.md --write
```

It takes about a minute per fight, so run it in the background. It puts a table under each
combat node's Composition: the foe groups that swing the result most, each with the win rate
(rested / worn) at the written count and two either side. These are the DM's levers during play
(the `encounter-dials` skill reads them). Re-run whenever the party or the fights change. If a
fight's node heading isn't `### Node <id> `, add `node: <heading text>` to that fight in the
spec.

## Guardrails

- The simulator has no grid and plays a competent, not optimal, party. Present its numbers as
  a guide ("about 40%"), never as a promise.
- Don't change PC stats to make an encounter work. The point is to test it against the party
  as it is.
- Commit the spec, the report and the dials report with the encounter on the `claude-code` branch workflow.
