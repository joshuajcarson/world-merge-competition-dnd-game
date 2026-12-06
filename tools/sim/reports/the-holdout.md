# Simulation: The Holdout

1000 runs. Party: Jack Mercer (Artificer 5, HP 48, AC 19), Mitch Saddlerash (Bard 5, HP 41, AC 17), Phil Bernard (He Is Risen Indeed) (Paladin 5, HP 54, AC 17), Gesus Christ 2 (He is Risen) (Monk 5, HP 38, AC 17).
Each run plays the fights in order with HP, slots and resources carried over (rests only where the spec says).

## Session

- Party finishes every fight: **4%**
- Total party kill somewhere: **96%**
- At least one PC dies: **12%**

## Fights

Played: share of runs that reach the fight and fight it. Win/TPK/death: of those. Win (fresh): the same fight alone with a fully rested party and no allies.

| Fight | Played | Win | Win (fresh) | TPK | PC death | Downs/fight | Rounds | Party HP lost | Slots used |
|---|---|---|---|---|---|---|---|---|---|
| B · The Picket | 100% | 98% | 98% | 2% | 0% | 0.5 | 4 (90%: 7) | 22% (90%: 56%) | 5.9 |
| C · The Larder | 98% | 57% | 81% | 43% | 5% | 3.8 | 5 (90%: 8) | 51% (90%: 84%) | 7.0 |
| D · The Drill Yard | 12% | 77% | 100% | 23% | 15% | 2.2 | 4 (90%: 6) | 25% (90%: 43%) | 3.0 |
| E · The Moon Tower | 53% | 56% | 68% | 44% | 7% | 2.7 | 5 (90%: 9) | 36% (90%: 80%) | 3.0 |
| F · The Booth and the Moon Throne | 30% | 13% | 69% | 87% | 3% | 4.6 | 3 (90%: 5) | 51% (90%: 75%) | 2.8 |

## Flags

- **B · The Picket is swingy:** party HP lost ranges 0%–56% (10th–90th percentile).
- **C · The Larder is too hard on its own:** a fully rested party wins only 81%.
- **C · The Larder is swingy:** party HP lost ranges 18%–84% (10th–90th percentile).
- **D · The Drill Yard is hard only after the fights before it:** fresh win 100%, but TPK in 23% of runs that reach it.
- **D · The Drill Yard kills PCs:** a PC dies in 15% of runs.
- **E · The Moon Tower is too hard on its own:** a fully rested party wins only 68%.
- **E · The Moon Tower is swingy:** party HP lost ranges 5%–80% (10th–90th percentile).
- **F · The Booth and the Moon Throne is too hard on its own:** a fully rested party wins only 69%.
- **F · The Booth and the Moon Throne is swingy:** party HP lost ranges 17%–75% (10th–90th percentile).

## Details

- **B · The Picket damage to the party** (share): Shadow Fae Picket 52%, Moon Elf Hunter 36%, Shadow Fae Lantern-Bearer 11%.
- **B · The Picket lever 'Cap the moonwell'** pulled in 58% of fights, around round 1.2.
- **B · The Picket** loses 0.2 allies per fight on average.
- **C · The Larder damage to the party** (share): Moon Elf Hunter 51%, Shadow Fae Picket 27%, Moon Elf Butcher 21%.
- **C · The Larder lever 'Tip a cauldron'** pulled in 50% of fights, around round 1.3.
- **C · The Larder lever 'Cap the pantry moonwell'** pulled in 60% of fights, around round 1.2.
- **C · The Larder** loses 0.6 allies per fight on average.
- **D · The Drill Yard damage to the party** (share): Moon Elf Hunter 73%, Shadow Fae Picket 21%, Moon Elf Netter 6%.
- **D · The Drill Yard lever 'Topple the score tower'** pulled in 40% of fights, around round 1.9.
- **D · The Drill Yard** is skipped (talked/sneaked past) 78% of the time it's reached.
- **D · The Drill Yard** loses 0.4 allies per fight on average.
- **E · The Moon Tower damage to the party** (share): Moon Elf Hunter 52%, Shadow Fae Picket 23%, Shadow Fae Lantern-Bearer 12%.
- **E · The Moon Tower lever 'Light the beacon'** pulled in 68% of fights, around round 2.2.
- **E · The Moon Tower** loses 1.3 allies per fight on average.
- **F · The Booth and the Moon Throne boss (The Head Chef)**: killed in 29% of fights, takes a median 2 turns, deals 40 damage on average (22% of party max HP); dead within 2 of its turns in 23%.
- **F · The Booth and the Moon Throne damage to the party** (share): Moon Elf Hunter 53%, The Head Chef 32%, Shadow Fae Picket 14%.
- **F · The Booth and the Moon Throne lever 'Ring the Last Bell'** pulled in 11% of fights, around round 4.4.
- **F · The Booth and the Moon Throne lever 'Cap the right moonwell'** pulled in 36% of fights, around round 1.1.
- **F · The Booth and the Moon Throne** loses 0.1 allies per fight on average.

## What the party used (per session, average)

- Jack Mercer: Cure Wounds 0.8, Defensive Field 1.5, Faerie Fire 0.1, Shatter 2.0, Shield 2.5, Thunderwave 0.5
- Mitch Saddlerash: Celestial Revelation 1.0, Dissonant Whispers 0.2, Faerie Fire 0.1, Healing Hands 0.2, Healing Word 1.2, Hypnotic Pattern 2.0, Phantasmal Force 0.0, Shatter 2.4, Vicious Mockery 0.4
- Phil Bernard (He Is Risen Indeed): Bless 0.6, Divine Smite 0.7, Hold Person 1.8, Hunter's Mark 0.9, Lay On Hands 0.7, Vow of Enmity 0.2
- Gesus Christ 2 (He is Risen): Deflect Attacks 4.6, Flurry of Blows 5.6, Stunning Strike 0.7

## Not modelled

- No grid or movement: everyone can reach everyone; melee foes prefer the front line; areas hit a few foes by size.
- Monsters ignore downed PCs; terrain only through the spec's levers; no fae pranks or Usher miscasting.
- Gesus Christ 2 (He is Risen): spells Darkness, Darkvision, Pass without Trace, Silence
- Monster actions: Moon Elf Butcher: Dinner Bell (Recharge 5-6); Moon Elf Netter: Reel In; Shadow Fae Lantern-Bearer: Gloom Lantern; Shadow Fae Lantern-Bearer: Shadow Hop; Shadow Fae Picket: Shadow Hop
