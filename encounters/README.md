# Encounters

Extended, multi-phase encounters that blend skill challenges and combat into
one branching scene — one file per encounter, named `<slug>.md`. Written by
the `encounter-weaver` skill.

## Entries

- [Chase Through the Grand Opening](chase-through-the-grand-opening.md) — Session 0 chase through Briarwood Mall's grand opening that runs straight into the World Merge Event.
- [Aether Breach at Briarwood](aether-breach-at-briarwood.md) — a wounded, high-CR Aether predator breaks into the mall; the level 1 party must fight, herd, or scare it off before it flees.
- [Mall Rats](mall-rats.md) — a merge-displaced closet opens onto an Administration storage sector for a cancelled ratkin race; the level 2 party has to clear it, rescue a hostage, and beat the reseal clock.
- [Swan Song](swan-song.md) — a flooded shrine between Scornubel and Briarwood, guarded by the Swanfolk; the level 2 party pushes through a territorial flock and a tragic boss while the chantry itself floods behind them.
- [Closing Time](closing-time.md) — the level 2 party fortifies Briarwood Mall's real weak points before whatever's outside — an Aether scavenger or a Faerun kobold raid, DM's choice — tests whichever one they left undone.
- [The Color Game](the-color-game.md) — the level 3 party competes for a Blood Bowl leadership seat against a rival Earth fragment while a rising Aether tide (and the Titans riding it) forces everyone toward high ground before time runs out.
- [The Long Climb](the-long-climb.md) — the Color Game's boss fight: the level 3 party takes on Meridian Peak's Warden and his duplicate-spawning reinforcements in a running battle up a flooding stairwell, racing to strip the Gamma token before Agent snatches the Queen away for ratings.
- [The Golden Goose Chase](the-golden-goose-chase.md) — the level 4 party races a cracking fragment, a beauty-obsessed orc cult, and a raiding Luck of Aether Leprechauns to find (and maybe rescue) a golden-egg-laying goose who used to be a very unhappy Earth woman.
- [Sweethearts of Sears](sweethearts-of-sears.md) — the Session 8 pregame: Agent pulls Dale and Renee out of the mall and drops them on a car lift surrounded by Aether wolves; the level 4 party deals with the pack and decides what to do with the couple.
- [The Demerit Comes Due](the-demerit-comes-due.md) — Blood Bowl Act Two opens: the level 4 party defends Briarwood's Pylon against the Hush Concord's gnomes and their Gale Organ in a broken-down parking lot, while a Sextonback eats the dead.
- [The Dust Flats](the-dust-flats.md) — the first territory: a Dust Bowl plain, a jackalope-folk derby, and a black dust wall on a clock.
- [The Verdigris Clearing](the-verdigris-clearing.md) — the second territory: a rainforest clearing where a poison-frog queen scores a performance out of ten.
- [A Glitch](a-glitch.md) — Session 9: the level 4 party crosses a Territory Map hex toward Meridian Peak, contests a Pylon against the Cult of the Swan and the Aether Hornback herd it is steering, and then finds a shed where Agent goes silent.
- [The Blue Wave](the-blue-wave.md) — the level 5 party heads west out of the shed's dead zone, gets a hidden per-player visit from Agent demanding back in, crosses a grassland valley, and fights a grudge-holding necromancer's zombie dinosaur herd before a distant dam explodes and sends a very blue wave down the valley.
- [The Underspill](the-underspill.md) — the level 5 party wakes lost in the Underdark after the Blue Wave, picks its own path through flooding, poison gas, faerzress mazes, spores, and a collapsing bridge, and escapes gemified, duergar, and the undefeated Bar-Bar Clan back to the surface.
- [Open Season](open-season.md) — Session 12: the Mall People spend Agent's Recall Privilege to pull the level 5 party home, where giant Aether Coyotes are hunting the mall's geese; a Wreckage track decides how much of Briarwood survives the night.
- [The Holdout](the-holdout.md) — a rogue dungeon that never closed: the level 5 party crawls a chain of Moon Elf outposts run by The Usher, a broken stage-manager process, recruits hunted elf defectors, and works out how to finish a set no cohort has ever completed.

---

Every file carries the frontmatter contract described in
`.claude/skills/encounter-weaver/references/dc-guide.md` so the GitHub Pages
site can index encounters without per-file special-casing.

## Conventions

- Encounter files are prep material through and through — the whole document
  is DM-facing by default, so `player_known` stays `false` at creation. It can
  be flipped to `true` later, but only after adding a short, non-spoiling
  `## The Hook` section and moving everything else (Premise onward) behind a
  `## DM Only` heading — see the frontmatter contract in
  `.claude/skills/encounter-weaver/references/dc-guide.md` for the exact
  pattern. Never publish the raw file as-is; it has no built-in player-facing
  half.
- DCs follow this campaign's fixed ladder (5/10/15/20), not default 5e
  difficulty numbers. See the DC guide above.
- No enemy statting or fight-difficulty calls happen until the party's tier
  or level is known — a file may ship with its combat notes explicitly
  marked pending that answer.
- The **Entries** list above is maintained by hand (by the skill on each
  write) so encounters stay reachable from the repo index.

[← Back to index](../README.md)
