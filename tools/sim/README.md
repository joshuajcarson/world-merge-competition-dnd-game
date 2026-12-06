# Encounter simulator

Plays an encounter's fights against the party's **current Roll20 stats** a thousand times and
reports which fights are too hard, which are walkovers, which bosses fold, and how much the
chain of fights wears the party down. It's a model, not a table, so read it as "where should I
look?" rather than as "this is what will happen".

| Path | What |
|---|---|
| `pcs.py` | Turns the Roll20 sheet dumps into combat profiles in `pcs/` |
| `pcs/<slug>.json` | One profile per PC: HP, AC, saves, attacks, save spells, heals, slots, resources, features |
| `pcs/overrides.json` | Numbers taken from the sheet where `pcs.py` can't work them out (each says why) |
| `sim.py` | The simulator and its report |
| `encounters/<slug>.yaml` | One spec per encounter: its fights, waves, levers and allies |
| `reports/<slug>.md` | The last report for each spec |
| `compare.py` | Runs a spec and named variants of it (fewer Hunters, a sure rest...) and prints one comparison table |
| `dials.py` | Works out each fight's tuning dials (foe counts a DM can change mid-session) and writes them into the encounter file |
| `reports/<slug>-dials.md` | The last dial tables for each spec |
| `test_sim.py` | Self-check. Its `SHEET` table holds each PC's HP and AC as the sheet shows them |

Needs PyYAML (already installed with the image tools). Run everything from the repo root.

## 1. Update the PC stats

1. `python tools/roll20/serve.py` (in the background).
2. In the Roll20 editor, as GM, through **Claude in Chrome** (the built-in browser fails
   Cloudflare), run in `javascript_tool`:
   ```js
   (0, eval)(await (await fetch('http://127.0.0.1:8765/export_pcs.js')).text()); await __exportPcs()
   ```
   This writes `tools/roll20/pcs/<slug>.json`, one raw sheet each. They're gitignored.
   The Roll20 name → slug list is `PCS` at the top of `tools/roll20/export_pcs.js`.
   Add new PCs there.
3. `python tools/sim/pcs.py` prints one line per PC. Check HP, AC, initiative and the best
   attack against the open sheets. If one is wrong, add the sheet's number to
   `pcs/overrides.json` with a `_why`, and update `SHEET` in `test_sim.py`.
4. `python tools/sim/test_sim.py` should print `ok`.

The `pc-stats-sync` skill runs these steps.

## 2. Write a spec for an encounter

```yaml
name: The Holdout
fights:
  - id: C                       # node id from the encounter file
    name: The Larder
    rest_before: long | short   # optional; rest_chance: 0.5 makes a short rest a coin flip
    skip_chance: 0.75           # optional: how often the party talks or sneaks past it
    boss: the-head-chef         # optional: gets boss stats and "too easy" flags
    hunted: true                # optional: foes attack allies first
    flee: {shadow-fae-picket: [moon-elf]}   # flees once no foe whose slug starts with these is up
    waves:
      - {round: 1, foes: {moon-elf-butcher: 1, moon-elf-hunter: 4}}
      - {round: 2, from: moonwell, foes: {moon-elf-netter: 2}}
      - {round: 5, every: 1, from: right-well, foes: {shadow-fae-picket: 4}}   # repeats each round
    levers:                     # what the party can do besides fight
      - {name: Cap the pantry moonwell, chance: 0.6, priority: true, from_round: 1,
         dc: 10, bonus: 5, successes: 1, effect: cancel_waves, source: moonwell}
      - {name: Tip a cauldron, chance: 0.5, dc: 10, bonus: 4, effect: damage,
         damage: 2d6, save: dex, save_dc: 12, targets: 3}
      - {name: Relief-party bluff, chance: 0.5, effect: surprise}
    allies:
      - {name: Sorrel Quietspoon, creature: sorrel-quietspoon, chance: 0.5}
```

- **Foes and allies** are slugs from `tools/roll20/npcs/`, so a creature has to go through
  `build_npcs.py` before it can be simulated. The simulator reads to-hit and damage,
  multiattack ("Two Cleaver attacks"), save actions ("DC 13 Constitution save: 16 (3d10)...",
  Recharge, "or Restrained (escape DC 12)"), conditional second damage ("against a Restrained
  target"), Starving, Pack Tactics, Fey Ancestry and Plate Up. Anything else it can't play is
  listed under "Not modelled" in the report.
- **Levers.** `chance` is how often this table thinks of it. A `priority` lever gets the
  party's weakest attacker's action every turn. Any other lever is taken by whoever has nothing
  better to do than `worth` damage (default 12). Effects: `cancel_waves` / `halve_waves` for one
  `source`, `end_fight` (counts as a win), `damage`, and `surprise` (the party acts first, foes
  lose round 1).
- **Allies** join with their `chance` and stay for the rest of the session until they die.

## 3. Run it

```
python tools/sim/sim.py tools/sim/encounters/the-holdout.yaml -n 1000 --out tools/sim/reports/the-holdout.md
```

`--seed N` makes a run repeatable. `--party slug ...` runs part of the party. 1,000 sessions
take a few seconds.

**Reading the report.** *Win (fresh)* plays each fight alone with a rested party, so you can
tell "this fight is too hard" from "the fights before it wore them down". The flags it raises:

- **too hard on its own**: fresh win under 90%.
- **hard only after the fights before it**: 5%+ TPK in the chain.
- **kills PCs**: a PC dies in 10%+ of runs.
- **walkover**: median HP lost under 10%.
- **swingy**: the 10th–90th percentile spread of HP lost is over 45 points.
- **drags**: the fight hits 15 rounds.
- **boss is too easy**: dead within 2 of its turns in 40%+ of fights, or deals under 12% of the party's HP.

## 4. Try fixes side by side

Write the candidate changes as named variants (a scratch file is fine) and run them all with one
seed, so the only difference is the change:

```
python tools/sim/compare.py tools/sim/encounters/the-holdout.yaml variants.yaml -n 1000
```

```yaml
- name: 2 fewer opening Hunters
  edits:
    - {fight: "*", wave: start, foe: moon-elf-hunter, add: -2}
- name: Sure rest before the Tower
  edits:
    - {fight: E, set: {rest_chance: 1.0}}
```

`fight` is an id, a list of ids or `"*"`. `wave` is `start`, `reinforcements`, `all` or a round
number. `add` changes a count, `to` sets it (0 removes the group). `set` sets keys on the fight.
The table gives full clear, TPK, and each fight's session win and fresh win per variant. Small
changes to the opening group usually beat bigger changes to reinforcements: the opening group acts
before the party's area spells and levers shape the fight.

## 5. Tuning dials for the table

Once the encounter is final, give the DM a way to adjust it live:

```
python tools/sim/dials.py tools/sim/encounters/the-holdout.yaml --out tools/sim/reports/the-holdout-dials.md --write
```

Every foe group in every wave (not the boss) is a dial. Each is tried at its written count and
two either side, with the fight played alone 300 times with the party rested and 300 times with
it worn (half HP, slots and resources). The four dials that move the worn win rate most go into
a table under the node's Composition, between `<!-- sim-dials:ID -->` markers, so re-running
replaces it. A fight finds its node by `node:` in the spec, or a heading `### Node <id> `. Takes
about a minute per fight. Gaps under 5 points are noise.

## How the party plays (competent, not optimal)

- Anyone whose best weapon is melee fights on the front line.
- Focus fire: kill what can die this turn, otherwise the most damage per hit point. Paralyzed
  foes go first for melee.
- Use the best expected-damage option: weapon routine (Extra Attack, GWF, Hunter's Mark),
  cantrips, area spells (Shatter, Thunderwave), Magic Missile, Hypnotic Pattern, Hold Person,
  Bless and Faerie Fire.
- Leveled slots are budgeted across the fights left before a long rest. They're spent more
  freely in a big fight (a boss is up, or the foes still to come outweigh the party's HP) or
  when the party is below half HP. Healers keep one slot back.
- Get a downed friend up first, with Healing Word, Lay On Hands, Hand of Healing, Cure Wounds
  or Healing Hands.
- Class kit: Divine Smite on big targets, Vow of Enmity on the boss, Flurry of Blows, Deflect
  Attacks, Stunning Strike, Shield, the Armorer's Defensive Field and Thunder Pulse taunt, Bardic
  Inspiration (with Dazzling Footwork's Unarmed Strike riding along), Lucky, and Celestial Revelation's extra damage.
- Between fights with no rest, downed PCs wake at 1 HP, the paladin spends Lay On Hands up to
  half HP, and Prayer of Healing goes out if the party is below half. A short rest spends hit
  dice up to 75% HP and refills short-rest resources.

## Known limits

- **No grid.** Anyone can reach anyone. At most 3 melee foes can be on one target. Melee-only
  foes spend their first turn closing in, and an area spell hits 1–5 foes by its size. Two
  creatures count as adjacent for a round after a melee attack between them: a ranged attack
  then has disadvantage, and a monster with a melee option switches to it against that enemy.
  Nobody steps away to shoot, and chokepoints and cover are ignored.
- Monsters never attack downed PCs, which flatters the party.
- Terrain, fae pranks, The Usher and social beats only exist as levers.
- A spell or feature the profile has but the brain doesn't know is listed under
  "Not modelled". Add it to `KNOWN` in `sim.py` and give it a branch in `pc_turn` or
  `control_options`.
