# Items

Generated magic items, one file per item, named `<slug>.md`. Written by the `magic-item-forge` skill.

## Entries

- [Thorn Belt of the Hollow World](thorn-belt-of-the-hollow-world.md) — Rare wondrous item (Requires Attunement); a Bar-Bar trophy, 2 charges that refill on kills, adds 3d8 piercing and a bleed to a melee hit.
- [Moonmaw's Fang](moonmaw-fang.md) — Uncommon wondrous item; salvaged from the Aether Coyote alpha, mimics a voice or sound and can track a fled beast (a reskin of the never-claimed Cindercrest fang).
- [Cohort 18 Slag Ring](cohort-18-slag-ring.md) — Rare ring; salvage from the merge the Administration lost.
- [Mall Security Keyring](mall-security-keyring.md) — Uncommon wondrous item; a night guard's keys that lock any door for eight hours.
- [Cindercrest Commendation Fang](cindercrest-commendation-fang.md) — Uncommon wondrous item; Agent's on-camera reward fang, warns of danger and can track a fled beast. *Never claimed; reskinned as Moonmaw's Fang.*
- [Fulgurite Splinter](fulgurite-splinter.md) — Uncommon wondrous item; single-use, cut from a spent Fulgurite, crush it to release one Overcharge effect.
- [Protein Shake](protein-shake.md) — Common potion; a GNC shelf item, single-use, heals 2d4+2.
- [Ginsu Knife](ginsu-knife.md) — Common weapon; an As Seen On TV display unit, single-use, one devastating cut.
- [Mood Ring](mood-ring.md) — Common ring; a Spencer Gifts spinner-rack find, single-use, forces one honest answer.
- [Aether Crystal Shard](aether-crystal-shard.md) — Uncommon wondrous item; red aether-battery salvage, single-use, adds 2d6 Force to your next hit.
- [Arcade Continue Token](arcade-continue-token.md) — Uncommon wondrous item; an Aladdin's Castle token, single-use, drops you to 1 HP instead of 0.
- [Tymora's Last Copper](tymoras-last-copper.md) — Uncommon wondrous item; a Shrine Row luck token, single-use, rerolls one failed roll.
- [Cultist's Chromatic Ampoule](cultists-chromatic-ampoule.md) — Uncommon potion; Cult of Tiamat field-issue, single-use thrown acid burst.
- [Hallowspring's Thanks](hallowsprings-thanks.md) — Rare wondrous item (Requires Attunement); a Scornubel coster's diplomatic gift, 4 charges, purifies water/food and cures disease or poison.
- [Jack's Spectrometer](jacks-spectrometer.md) — Uncommon wondrous item; a long-term-project build, automatically detects non-visible-spectrum radiation within 30 feet.
- [The R2 Rig](r2-rig.md) — Uncommon armor (splint); a long-term-project build, +2 to Investigation checks while worn.
- [Bug Spray](bug-spray.md) — Common wondrous item; single-use, 2d6 poison plus disadvantage to vermin/swarms/parasites in a 15-ft cone.
- [Fire Extinguisher](fire-extinguisher.md) — Uncommon wondrous item; single-use, 3d6 cold in a 15-ft cone and extinguishes nonmagical fire.
- [Meridian Peak Field Stimulant](meridian-peak-field-stimulant.md) — Rare potion; single-use, stolen Meridian Peak medicine, heals 8d4+8 and revives from 0 HP.
- [Helm's Steady Hand](helms-steady-hand.md) — Common wondrous item; single-use reaction, reduces damage from one attack by 1d10.
- [Stewie's Parting Shot](stewies-parting-shot.md) — Uncommon thrown weapon; single-use, scavenged incendiary flask, 3d6 fire in a 10-ft radius.
- [Council Evacuation Flare](council-evacuation-flare.md) — Rare wondrous item; single-use, teleports you and up to three allies 60 feet.
- [Jack's Grappling Hook](jacks-grappling-hook.md) — Common wondrous item; reusable field-built grapple and cable for crossing gaps.
- [Polaroid One Step, Last Exposure](polaroid-one-step-last-exposure.md) — Uncommon wondrous item; single-use, one photograph that shows a subject's true form and any invisible creatures within 15 feet.
- [Dessarin Ford Seeker Arrow](dessarin-ford-seeker-arrow.md) — Uncommon arrow; single-use +1 shot that ignores cover and outlines the target so it can't hide.
- [Leviathan Rib-Barb](leviathan-rib-barb.md) — Uncommon thrown weapon; single-use, 4d6 piercing and restrains a Large or smaller target.
- [ADMIN Mute Button, Mk. III](admin-mute-button-mk-iii.md) — Uncommon wondrous item; single-use, a 20-foot sphere of silence for 1 minute.

---


Every file carries the frontmatter contract below so the GitHub Pages site can index items without per-file special-casing.

## Frontmatter contract

| Field | Type | Notes |
|---|---|---|
| `name` | string | Display name. |
| `title` | string | Same string as `name`. Jekyll reserves `name` for the filename, so the site reads `title`. |
| `slug` | string | Must match the filename. Lowercase, hyphenated. |
| `type` | string | Always `item`. This is what the site's index pages filter on — an entry without it renders nowhere. |
| `rarity` | enum | `Common`, `Uncommon`, `Rare`, `Very Rare`, `Legendary`, `Artifact`. |
| `item_type` | enum | `weapon`, `armor`, `wondrous`, `potion`, `scroll`, `ring`, `rod`, `staff`, `wand`. |
| `attunement` | `false` or string | The full attunement clause when true, e.g. `"Requires Attunement by a Cleric"`. |
| `origin` | enum | Which merged world it came from: `faerun`, `tiamat`, `aether`, `earth`, `administration`, `unknown`. |
| `theme` | string | Short motif phrase. |
| `tags` | list | Free-form, for site filtering. |
| `charges` | int | `0` if none. |
| `cursed` | bool | Curse mechanics live in `## DM Notes`, never in player-facing text. |
| `created` | date | `YYYY-MM-DD`. |
| `source` | string | `magic-item-forge`, or `manual` for hand-written items. |
| `player_known` | bool | **Publication gate.** Always `false` at creation. The site publishes only `true`. |

## Conventions

- Filenames are stable. Renaming an item means a new file plus a deliberate decision about the old one — the skill never overwrites an existing slug.
- Hand-written items are welcome; set `source: manual` and keep the same frontmatter fields.
- `player_known: true` is a DM action, not a generation-time default.
- The **Entries** list above is maintained by hand (by the skill on each write) so items stay reachable when browsing the repo. The Pages site builds its own list from frontmatter (`items/index.html`), showing players only `player_known: true` items (the rest appear in the `?dm=1` view).

[← Back to index](../README.md)
