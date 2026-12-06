# Simulation: The Holdout

1000 runs. Party: Jack Mercer (Artificer 5, HP 48, AC 19), Mitch Saddlerash (Bard 5, HP 41, AC 17), Phil Bernard (He Is Risen Indeed) (Paladin 5, HP 54, AC 17), Gesus Christ (Monk 4, HP 29, AC 15).
Each run plays the fights in order with HP, slots and resources carried over (rests only where the spec says).

## Session

- Party finishes every fight: **1%**
- Total party kill somewhere: **99%**
- At least one PC dies: **8%**

## Fights

Played: share of runs that reach the fight and fight it. Win/TPK/death: of those. Win (fresh): the same fight alone with a fully rested party and no allies.

| Fight | Played | Win | Win (fresh) | TPK | PC death | Downs/fight | Rounds | Party HP lost | Slots used |
|---|---|---|---|---|---|---|---|---|---|
| B · The Picket | 100% | 97% | 95% | 3% | 0% | 0.8 | 5 (90%: 7) | 26% (90%: 62%) | 6.3 |
| C · The Larder | 97% | 41% | 72% | 59% | 5% | 4.7 | 5 (90%: 8) | 60% (90%: 90%) | 7.1 |
| D · The Drill Yard | 12% | 71% | 100% | 29% | 7% | 2.5 | 5 (90%: 7) | 27% (90%: 45%) | 3.1 |
| E · The Moon Tower | 36% | 46% | 61% | 54% | 3% | 3.3 | 5 (90%: 8) | 41% (90%: 82%) | 3.1 |
| F · The Booth and the Moon Throne | 17% | 7% | 66% | 93% | 2% | 5.2 | 3 (90%: 4) | 51% (90%: 78%) | 2.9 |

## Flags

- **B · The Picket is swingy:** party HP lost ranges 2%–62% (10th–90th percentile).
- **C · The Larder is too hard on its own:** a fully rested party wins only 72%.
- **C · The Larder is swingy:** party HP lost ranges 23%–90% (10th–90th percentile).
- **D · The Drill Yard is hard only after the fights before it:** fresh win 100%, but TPK in 29% of runs that reach it.
- **E · The Moon Tower is too hard on its own:** a fully rested party wins only 61%.
- **E · The Moon Tower is swingy:** party HP lost ranges 9%–82% (10th–90th percentile).
- **F · The Booth and the Moon Throne is too hard on its own:** a fully rested party wins only 66%.
- **F · The Booth and the Moon Throne is swingy:** party HP lost ranges 20%–78% (10th–90th percentile).

## Details

- **B · The Picket damage to the party** (share): Shadow Fae Picket 53%, Moon Elf Hunter 34%, Shadow Fae Lantern-Bearer 11%.
- **B · The Picket lever 'Cap the moonwell'** pulled in 58% of fights, around round 1.2.
- **B · The Picket** loses 0.2 allies per fight on average.
- **C · The Larder damage to the party** (share): Moon Elf Hunter 51%, Shadow Fae Picket 28%, Moon Elf Butcher 20%.
- **C · The Larder lever 'Cap the pantry moonwell'** pulled in 60% of fights, around round 1.3.
- **C · The Larder lever 'Tip a cauldron'** pulled in 47% of fights, around round 1.3.
- **C · The Larder** loses 0.6 allies per fight on average.
- **D · The Drill Yard damage to the party** (share): Moon Elf Hunter 76%, Shadow Fae Picket 19%, Moon Elf Netter 5%.
- **D · The Drill Yard lever 'Topple the score tower'** pulled in 34% of fights, around round 1.5.
- **D · The Drill Yard** is skipped (talked/sneaked past) 69% of the time it's reached.
- **D · The Drill Yard** loses 0.4 allies per fight on average.
- **E · The Moon Tower damage to the party** (share): Moon Elf Hunter 51%, Shadow Fae Picket 24%, Shadow Fae Lantern-Bearer 13%.
- **E · The Moon Tower lever 'Light the beacon'** pulled in 64% of fights, around round 2.2.
- **E · The Moon Tower** loses 1.4 allies per fight on average.
- **F · The Booth and the Moon Throne boss (The Head Chef)**: killed in 20% of fights, takes a median 2 turns, deals 39 damage on average (23% of party max HP); dead within 2 of its turns in 15%.
- **F · The Booth and the Moon Throne damage to the party** (share): Moon Elf Hunter 54%, The Head Chef 31%, Shadow Fae Picket 14%.
- **F · The Booth and the Moon Throne lever 'Cap the right moonwell'** pulled in 40% of fights, around round 1.1.
- **F · The Booth and the Moon Throne lever 'Ring the Last Bell'** pulled in 6% of fights, around round 4.1.
- **F · The Booth and the Moon Throne** loses 0.0 allies per fight on average.

## What the party used (per session, average)

- Jack Mercer: Cure Wounds 0.9, Defensive Field 1.4, Faerie Fire 0.1, Shatter 2.0, Shield 2.5, Thunderwave 0.5
- Mitch Saddlerash: Celestial Revelation 1.0, Dissonant Whispers 0.2, Faerie Fire 0.1, Healing Hands 0.3, Healing Word 1.3, Hypnotic Pattern 1.9, Phantasmal Force 0.0, Shatter 2.3, Vicious Mockery 0.3
- Phil Bernard (He Is Risen Indeed): Bless 0.7, Divine Smite 0.5, Hold Person 1.8, Hunter's Mark 0.8, Lay On Hands 0.8, Vow of Enmity 0.1
- Gesus Christ: Deflect Attacks 4.7, Flurry of Blows 4.6, Hand of Healing 0.1

## Not modelled

- No grid or movement: everyone can reach everyone; melee foes prefer the front line; areas hit a few foes by size.
- Monsters ignore downed PCs; terrain only through the spec's levers; no fae pranks or Usher miscasting.
- Monster actions: Moon Elf Butcher: Dinner Bell (Recharge 5-6); Moon Elf Netter: Reel In; Shadow Fae Lantern-Bearer: Gloom Lantern; Shadow Fae Lantern-Bearer: Shadow Hop; Shadow Fae Picket: Shadow Hop
