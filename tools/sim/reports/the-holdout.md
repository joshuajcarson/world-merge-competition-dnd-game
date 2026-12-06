# Simulation: The Holdout

1000 runs. Party: Jack Mercer (Artificer 5, HP 48, AC 19), Mitch Saddlerash (Bard 5, HP 41, AC 17), Phil Bernard (He Is Risen Indeed) (Paladin 5, HP 54, AC 17), Gesus Christ 2 (He is Risen) (Monk 5, HP 38, AC 17).
Each run plays the fights in order with HP, slots and resources carried over (rests only where the spec says).

## Session

- Party finishes every fight: **52%**
- Total party kill somewhere: **45%**
- At least one PC dies: **8%**

## Fights

Played: share of runs that reach the fight and fight it. Win/TPK/death: of those. Win (fresh): the same fight alone with a fully rested party and no allies.

| Fight | Played | Win | Win (fresh) | TPK | PC death | Downs/fight | Rounds | Party HP lost | Slots used |
|---|---|---|---|---|---|---|---|---|---|
| B · The Picket | 100% | 100% | 100% | 0% | 0% | 0.0 | 3 (90%: 5) | 7% (90%: 26%) | 3.9 |
| C · The Larder | 100% | 94% | 99% | 6% | 2% | 1.1 | 5 (90%: 8) | 23% (90%: 59%) | 5.8 |
| D · The Drill Yard | 24% | 98% | 100% | 2% | 2% | 0.3 | 3 (90%: 4) | 10% (90%: 19%) | 1.3 |
| E · The Moon Tower | 93% | 96% | 92% | 4% | 2% | 0.5 | 4 (90%: 9) | 7% (90%: 45%) | 2.9 |
| F · The Booth and the Moon Throne | 89% | 58% | 84% | 39% | 3% | 3.2 | 5 (90%: 8) | 46% (90%: 81%) | 3.9 |

## Flags

- **B · The Picket is a walkover:** median party HP lost 7%, almost no one drops.
- **C · The Larder is hard only after the fights before it:** fresh win 99%, but TPK in 6% of runs that reach it.
- **C · The Larder is swingy:** party HP lost ranges 6%–59% (10th–90th percentile).
- **F · The Booth and the Moon Throne is too hard on its own:** a fully rested party wins only 84%.
- **F · The Booth and the Moon Throne is swingy:** party HP lost ranges 15%–81% (10th–90th percentile).
- **F · The Booth and the Moon Throne boss is too easy:** dead within 2 of its turns in 54% of fights, deals only 41 damage on average.

## Details

- **B · The Picket damage to the party** (share): Shadow Fae Picket 59%, Moon Elf Hunter 26%, Shadow Fae Lantern-Bearer 13%.
- **B · The Picket lever 'Cap the moonwell'** pulled in 58% of fights, around round 1.2.
- **B · The Picket** loses 0.1 allies per fight on average.
- **C · The Larder damage to the party** (share): Moon Elf Hunter 38%, Moon Elf Butcher 31%, Shadow Fae Picket 29%.
- **C · The Larder lever 'Cap the pantry moonwell'** pulled in 58% of fights, around round 1.2.
- **C · The Larder lever 'Tip a cauldron'** pulled in 49% of fights, around round 1.3.
- **C · The Larder** loses 0.4 allies per fight on average.
- **D · The Drill Yard damage to the party** (share): Moon Elf Hunter 64%, Shadow Fae Picket 26%, Moon Elf Netter 10%.
- **D · The Drill Yard lever 'Topple the score tower'** pulled in 39% of fights, around round 1.7.
- **D · The Drill Yard** is skipped (talked/sneaked past) 74% of the time it's reached.
- **D · The Drill Yard** loses 0.1 allies per fight on average.
- **E · The Moon Tower damage to the party** (share): Moon Elf Hunter 35%, Moon Elf Butcher 26%, Shadow Fae Picket 22%.
- **E · The Moon Tower lever 'Light the beacon'** pulled in 71% of fights, around round 2.2.
- **E · The Moon Tower** loses 0.9 allies per fight on average.
- **F · The Booth and the Moon Throne boss (The Head Chef)**: killed in 76% of fights, takes a median 2 turns, deals 41 damage on average (23% of party max HP); dead within 2 of its turns in 54%.
- **F · The Booth and the Moon Throne damage to the party** (share): Moon Elf Hunter 43%, The Head Chef 30%, Shadow Fae Picket 17%.
- **F · The Booth and the Moon Throne lever 'Ring the Last Bell'** pulled in 50% of fights, around round 4.8.
- **F · The Booth and the Moon Throne lever 'Cap the right moonwell'** pulled in 40% of fights, around round 1.2.
- **F · The Booth and the Moon Throne** loses 0.6 allies per fight on average.

## What the party used (per session, average)

- Jack Mercer: Cure Wounds 0.5, Defensive Field 1.4, Faerie Fire 0.0, Shatter 2.0, Shield 2.3, Thunderwave 0.9
- Mitch Saddlerash: Agile Strikes 7.6, Celestial Revelation 1.0, Dissonant Whispers 0.3, Faerie Fire 0.1, Healing Hands 0.2, Healing Word 1.0, Hypnotic Pattern 2.0, Phantasmal Force 0.0, Shatter 2.6, Vicious Mockery 1.1
- Phil Bernard (He Is Risen Indeed): Bless 0.5, Divine Smite 1.9, Hold Person 1.9, Hunter's Mark 1.1, Lay On Hands 0.5, Vow of Enmity 0.9
- Gesus Christ 2 (He is Risen): Deflect Attacks 3.8, Flurry of Blows 8.0, Stunning Strike 1.6

## Not modelled

- No grid or movement: everyone can reach everyone; melee foes prefer the front line; areas hit a few foes by size.
- Monsters ignore downed PCs; terrain only through the spec's levers; no fae pranks or Usher miscasting.
- Gesus Christ 2 (He is Risen): spells Darkness, Darkvision, Pass without Trace, Silence
- Monster actions: Moon Elf Butcher: Dinner Bell (Recharge 5-6); Moon Elf Netter: Reel In; Shadow Fae Lantern-Bearer: Gloom Lantern; Shadow Fae Lantern-Bearer: Shadow Hop; Shadow Fae Picket: Shadow Hop
