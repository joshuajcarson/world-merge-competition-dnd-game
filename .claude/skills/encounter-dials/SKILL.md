---
name: encounter-dials
description: Mid-session help for the DM when a fight runs hotter or colder than planned. Reads the node's tuning-dials table (written by tools/sim/dials.py into the encounter file) and says which foe count to change, by how much, and what the simulator expects after. Use when the user says things like "they're steamrolling the Larder", "the party's getting wrecked, what do I pull?", "Phil's down already and wave 2 is next", "make the next fight harder", or asks how to adjust an encounter during play.
---

# Encounter Dials

The user is probably at the table. Answer in a few lines, fast. No long runs.

## 1. Find the table

- Open the encounter file in `encounters/` and the node they mean. Its table sits under
  **Composition**, between `<!-- sim-dials:ID -->` markers.
- No table? Run `python tools/sim/dials.py tools/sim/encounters/<slug>.yaml -n 100` for a quick
  rough version (about 25 seconds a fight; `--write` only if they want it saved). No spec at all?
  Use the guide in step 3 and say it's a guess.

## 2. Read the party's state, pick the column

- **Rested** column: the party arrived near full. **Worn** column: about half HP and resources,
  or someone already down.
- Too hard: pick the dial whose next step down raises their column the most, ideally a wave that
  **hasn't arrived yet**, so the players never see the change. Too easy: the reverse, still
  preferring waves not yet on the table.
- One step at a time. Gaps under 5 points are noise.

## 3. Answer

One line per suggestion: what to change, the win rate now, the win rate after. For example:
"Round 3 back door: send 2 Hunters, not 4. Worn win 67% → 84%." Then a fiction cover in a
sentence if it helps (the well sputters, the second squad is busy eating).

Without a table, the rule of thumb from the Holdout's runs: taking two ranged attackers out of a
wave helps more than taking four melee ones out, and an unseen reinforcement wave is the safest
thing to change.

## Guardrails

- Never change the PCs' stats or a boss's statblock mid-fight. Only foe counts, wave timing and
  whether a wave comes.
- Don't edit the encounter file unless the user asks. After the session, if the same dial got
  turned every time, suggest fixing the Composition itself (`encounter-sim`).
