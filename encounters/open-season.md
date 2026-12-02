---
name: "Open Season"
title: "Open Season"
slug: open-season
type: encounter
origin: merged
tags: [siege, defense, briarwood-mall, aether-coyotes, way-of-the-gander, ratkin, refugees, callback, session-12]
party_tier: "level 5"
party_size: "4"
created: 2026-12-01
updated: 2026-12-01
source: encounter-weaver
player_known: false
---

# Open Season

## Premise

While the party was lost in the Underspill, the mall held off a raid on its own, live on the
broadcast, and the ratings were good enough that [Agent](../world/npcs/agent.md) handed the
Mall People a prize: a **one-time Recall Privilege**. They spend it now. The
[Ore Lift](the-underspill.md) doors open, and instead of the surface, the party steps out of the
freight elevator in [Briarwood Mall](../world/places/briarwood-mall.md)'s loading dock.

They were called back because a pack of giant [Aether Coyotes](../world/races/aether-coyotes.md)
is circling the mall, and coyotes hunt geese. Briarwood is full of geese now:
[Carol](../world/npcs/carol.md) in the fountain, the [Way of the Gander](../world/factions/way-of-the-gander.md)'s
sacred flock, and the Holy Goose himself, [Geezus](../world/people/sesug-tsirch.md). The party
has a few minutes to get the defense ready, and then a long night to keep everything they built
from being torn apart. **The worse they do, the more of the mall gets wrecked.**

Agent is calling it *Nature Week*.

## Escalation Trigger(s)

1. **The First Howl (hard trigger, end of Node B).** Prep time ends when the pack howls from
   every side at once. From here, coyotes are in play anywhere the party isn't. Combat is live at
   C, D and E.
2. **Moonmaw Comes In (hard trigger, Node F).** Fires when the **Wreckage track reaches 5**, or
   once the party has resolved two of C/D/E, whichever comes first. The alpha,
   [Moonmaw](../world/npcs/moonmaw.md), stops testing the walls and goes straight for the fountain
   court. Every coyote left on the map follows it. This is the boss fight, but the pack will still
   break if Moonmaw does.

Neither trigger forces initiative. Coyotes are cowards in the trickster sense: they probe, feint,
mimic and run. A party that makes the pack's life miserable can win scenes without a stand-up fight.

## Party

- **Tier/level:** level 5 (as for The Underspill). If they leveled to 6 at the end of Session 11,
  add one Aether Coyote to Node G.
- **Size:** 4 — [Phil](../world/people/phil-bernard.md) (Rob),
  [Jack](../world/people/jack-mercer.md) (Morgan), [Mitch](../world/people/mitch-saddlerash.md)
  (Nathan), [Geezus](../world/people/sesug-tsirch.md) (David).
- **Geezus is prey.** He is a humanoid goose. Every coyote prefers him as a target over anyone else
  in reach. Tell David this at the table as soon as the first coyote sees him; it's funnier and
  fairer said aloud.
- **Allies are real.** The militia that earned the Recall fights beside the party. Allies don't get
  full statblocks; see **Militia Help** under Combat Notes.

## The Wreckage Track

Keep a visible counter from **0 to 10** (a d10 on the table works). Failed checks, unguarded
fronts, and coyotes left loose add Wreckage. When the track **reaches** a number, that place is
wrecked. Read it out as it happens. Every location here is a callback to something the party built,
saved, or promised.

| Wreckage | What's lost | Callback |
|---|---|---|
| 1 | Geezus's indoor garden is dug up and trampled. | Session 6 (the broken-glass garden) |
| 2 | The [Mattress King](../world/places/mattress-king.md) is shredded. The party has nowhere good to sleep next session. | Where the party sleeps |
| 3 | Dale and Gary's moonshine still in Sears is smashed (again). | Session 8, Pylons and Moonshine |
| 4 | Carol's custom goose toilet is destroyed. She will bring this up. | Session 7's deal |
| 5 | The food court is torn apart; rations are lost. **Fires Node F if it hasn't already.** | Session 2 food shortage |
| 6 | The basement prison's wall cracks. Two [Hush Concord](../world/factions/the-hush-concord.md) gnomes get loose (they hide, they don't fight). | Session 9's prison |
| 7 | Part of the outer refugee commune burns. Some refugees leave for good. | Session 2's commune |
| 8 | The fountain is broken. The Pylon is exposed; if Moonmaw's pack holds the court for a full round, Briarwood takes a demerit. | The Pylon, Carol's fountain |
| 9 | A goose is taken: a member of the sacred flock, or Carol if no one is guarding her. | The whole prompt |
| 10 | The skylights come down. The mall is a ruin for next session, but its people are alive. | — |

**Lowering it.** A clean success that the node says "removes 1 Wreckage" takes the counter down,
but places already wrecked stay wrecked.

## Node Graph

The party starts at A, preps at B, then splits time across three fronts (C, D, E) in any order
until Moonmaw comes in. They can't be everywhere: **any of C/D/E the party never visits adds 2
Wreckage when Node F fires** (the militia holds what it can).

{% raw %}
```mermaid
flowchart TD
    A{{"A · The Recall"}}
    B["B · Muster"]
    T1{{"First Howl"}}
    C[["C · The Commune Outside"]]
    D[["D · The Rat Runs"]]
    E[["E · Sears, Again"]]
    F{{"F · Moonmaw Comes In"}}
    G[["G · The Fountain Court"]]

    EndHeld(["Ending: Home Field Advantage"])
    EndWrecked(["Ending: We Held, Mostly"])
    EndTaken(["Ending: One Goose Short"])
    EndChase(["Ending: The Hunt Goes Out"])

    A -->|"briefing"| B
    B -->|"prep ends"| T1
    T1 --> C
    T1 --> D
    T1 --> E
    C -.->|"Wreckage 5 or two fronts done"| F
    D -.->|"Wreckage 5 or two fronts done"| F
    E -.->|"Wreckage 5 or two fronts done"| F
    D -->|"get behind the pack"| G
    F --> G
    G -->|"Moonmaw breaks, Wreckage 0-3"| EndHeld
    G -->|"Moonmaw breaks, Wreckage 4-8"| EndWrecked
    G -->|"Wreckage hits 9"| EndTaken
    G -->|"Moonmaw flees hurt"| EndChase
```
{% endraw %}

Legend: rectangle = skill node, subroutine box = combat is live, hexagon = a hard trigger, stadium = an ending.

### Node A — The Recall

**Situation:** The Ore Lift shudders, the light goes static-green, and Agent's voice rides the
elevator music: *"Contestants! You have been* RECALLED. *Your home crowd spent its prize on you.
Isn't that sweet? Seven out of ten. Don't make them regret it."* The doors open onto Briarwood's
loading dock. Waiting for them:

- **[Ironquill](../world/npcs/ironquill.md)**, in his plate, with a fresh dent he is visibly proud
  of. He commanded the ratkin in the raid that earned the Recall and wants that noticed.
- **Bettany Cole** *(new, not yet filed)*, a Scornubel-road refugee whose village Tiamat burned,
  a Gander convert, now warden of the outer commune. She did most of the shouting during the raid.
- A **Bahamut convert** (Session 6) carrying a goose under one arm, because the flock is
  panicking and he did not know what else to do.

They explain fast: something has been circling since dusk. Big, a pale purple-grey, laughing like
coyotes. It killed two of the flock's geese out by the drainage ditch. It hasn't come in yet.

**Approaches:**
- *Hear the whole report* — no check. Learn the pack has been testing three places: the commune,
  the service corridors, and the Sears bay doors.
- *Read Ironquill* — DC 10 Insight. He's hiding a wound under the plate; he can fight, but he will
  fall in a real fight unless someone heals him (Medicine DC 10 or any healing). A healed Ironquill
  is worth a free success at Node D.
- *Ask what the Recall cost* — DC 10 Persuasion with Bettany, or no check for Mitch or Phil. It was
  their one prize. They could have used it on food or a wall. They chose the party. (No mechanics.
  Let it land.)

→ Node B.

**Scene Backdrop.** Theater of the mind. Ironquill meets the party at the freight elevator, dent and all.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, a proud rat-man knight standing upright on the right side of the picture, the head of a giant brown rat with round ears, pointed snout and long whiskers, long bare pink tail, wearing full polished steel plate armor, behind him the concrete loading dock of a 1990s American shopping mall at dusk, open steel freight elevator doors glowing with green static light, two ragged refugees holding lanterns and a white goose in the background, stacked pallets
```

![Scene: The Recall](../assets/images/encounters/open-season/node-a.png)

### Node B — Muster

**Situation:** Agent puts a countdown on every dead monitor in the mall: **three minutes**. Run
this as a quick prep round. **Each PC gets one prep action.** Every listed job the party skips is
done badly by the militia instead (no bonus, no penalty).

**Approaches:**
- *Bring the commune inside* — DC 10 Persuasion or Intimidation (Mitch has advantage; they pledged
  to the Gander). Success: Node C starts with half the refugees already in. Failure: they won't
  leave their shelters, and Node C starts at full panic.
- *Lock the back-of-house* — DC 10 Athletics or thieves' tools; **automatic** for Phil with the
  [Mall Security Keyring](../items/mall-security-keyring.md) (that's exactly what it's for).
  Success: Node D's first coyote has to break a door, which buys a round.
- *Re-hang the Sears bay doors* — DC 15 Athletics or tinker's tools (Jack has advantage; this is his
  job). This is the same wall the [Aether Wolves](../world/races/aether-wolves.md) came through in
  Session 8. Success: Node E starts with the doors shut.
- *Get the flock and Carol under cover* — DC 10 Animal Handling (Geezus has advantage, the flock
  follows him), or DC 15 Persuasion with Carol, who does not want to leave her fountain. Success:
  the Wreckage 9 entry can't take a goose unless Moonmaw personally reaches the fountain.
- *Use the moonshine* — Dale has a fresh batch (Phil gave him a permit). DC 10 Persuasion with Dale,
  or confiscate it again (no check, but Gary sulks and Dale won't help at Node E). Gives the party
  **3 firebombs** (thrown, range 20/60, 2d6 fire in a 5-ft radius, DC 12 Dex for half).
- *Something clever.* Any other plan that makes sense, DC 10 or 15 by plausibility. A good one
  removes 1 Wreckage before it's ever added.

At the end of B, the **First Howl** fires. The howling comes from every direction, and some of it is
in voices. One coyote does a perfect goose honk. Another, very clearly, says *"Geezus?"*

**Scene Backdrop.** Theater of the mind. Three minutes on the clock and the whole mall scrambling.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, completely empty and uninhabited, the dim two-story promenade of a 1990s indoor shopping mall at night, a store window full of old television sets all glowing with the same green countdown, half-built barricades of shopping carts, mall benches and potted plants, closed metal security grilles, long shadows
```

![Scene: Muster](../assets/images/encounters/open-season/node-b.png)

### Node C — The Commune Outside

**Situation:** The refugee commune is tarps, cookfires and a few hundred people between the
parking lot and the mall doors. Three coyotes slide in through the dark, cutting off stragglers and
heading for the camp's geese.

**Approaches:**
- *Get people moving* — DC 10 Persuasion or Intimidation, each success moves a third of the camp
  inside. Three successes empties it. Each failure: +1 Wreckage.
- *Kill the lights, or light everything* — DC 10 Survival or a light/darkness spell. Coyotes hunt by
  sound and movement. Dousing the fires gives coyote attacks disadvantage for 1 round; a ring of
  fire (moonshine, magic) holds them off the camp for 2 rounds.
- *Pick off the stragglers' hunters* — combat: **2 Aether Coyotes**. A third joins if the commune
  wasn't brought inside at Node B. Bettany and a handful of militia fight beside the party.
- *Sacrifice the camp* — leave the shelters, save the people. Automatically +1 Wreckage, no fight.
  The refugees remember who chose this, either way.

**Resolved when:** the camp is empty, or the coyotes here are dead or driven off. A clean resolution
(camp empty, no one taken) removes 1 Wreckage.

**Scene Backdrop.** Theater of the mind. The commune outside, with the pack at the edge of the light.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, completely empty and uninhabited, a refugee camp of tarps, tents and small cookfires spread across a cracked weedy parking lot at night, the lit glass entrance of a 1990s shopping mall behind it, at the edge of the darkness several huge lean coyote silhouettes with glowing yellow eyes
```

![Scene: The Commune Outside](../assets/images/encounters/open-season/node-c.png)

### Node D — The Rat Runs

**Situation:** The ratkin know the mall's service corridors better than anyone, and the spaces
between them that shouldn't exist, like the extra janitor's closet from Session 0. Ironquill reports
that two coyotes got into the back-of-house and are using it the way the ratkin do: unseen,
fast, coming out anywhere. Bites have already turned up in the security office.

**Approaches:**
- *Let the ratkin guide you* — DC 10 Survival or Perception (advantage if Ironquill was healed at
  A). Success: the party finds the coyotes before they find the party; the party gets a surprise
  round.
- *Follow the mimicry* — the coyotes are calling in voices from the vents (a goose, a child, Phil's
  militia whistle). DC 15 Insight to tell which one is real. Failure: someone goes to a fake voice
  and starts the fight alone, 30 feet from the others.
- *Fight in the corridors* — combat: **2 Aether Coyotes** in tight corridors (Large creatures
  squeezing; they lose their Pack Tactics advantage in single-file stretches). The ratkin hold one
  end.
- *Seal them in* — Mall Security Keyring, a DC 15 Athletics check to drop a fire door, or a spell.
  Traps the coyotes in back-of-house for the rest of the night. **Removes 1 Wreckage** but they're
  still alive, and Moonmaw's howl can bring them out through the extra closet at Node G.
- *Get behind the pack* — the ratkin show the party a crawlway that comes out above the fountain
  court. If the party takes it, they start Node G **already in position on the upper balcony**, and
  Moonmaw is surprised on round 1.

**Resolved when:** both coyotes are dead, sealed in, or fled.

**Scene Backdrop.** Theater of the mind. Ironquill leads the ratkin through the service corridors.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, a narrow dim service corridor behind a 1990s shopping mall, exposed pipes, buzzing fluorescent tubes, red exit signs, a row of janitor closet doors, a proud rat-man knight standing upright, the head of a giant brown rat with round ears, pointed snout and long whiskers, long bare pink tail, wearing full polished steel plate armor, a deep crumpled caved-in dent smashed into the center of his shiny breastplate, holding up a lantern, a few smaller rat-folk in mismatched armor behind him, glowing yellow eyes watching from a broken air vent
```

![Scene: The Rat Runs](../assets/images/encounters/open-season/node-d.png)

### Node E — Sears, Again

**Situation:** The same Sears, the same auto center, the same roll-up bay doors as Session 8. Dale
and Gary have barricaded themselves behind the still with Renee covering them. If the bay doors
weren't re-hung at B, they're already open and two coyotes are inside, nosing at the moonshine.

**Approaches:**
- *Hold the doors* — DC 15 Athletics to drag a bay door down under attack, or keep them shut if Jack
  re-hung them at B. Doors shut: the coyotes have to come in through the store side, and the party
  picks the ground.
- *Lure them with a decoy goose* — DC 10 Deception or Performance (honking counts). Geezus can do
  this without a check, but it works by being the bait: both coyotes go for him, with advantage.
- *Fight among the tire racks* — combat: **2 Aether Coyotes**. Renee and Dale fight alongside (see
  their files). The moonshine still is a hazard: any fire damage within 10 feet of it sets it off
  (3d6 fire, 10-ft radius, DC 13 Dex for half), which also wrecks it (Wreckage 3's entry happens
  regardless of the counter, but adds no extra Wreckage).
- *Make Renee do it* — DC 10 Persuasion or Intimidation. The gunslinging wizard hits one coyote
  with *Shatter* (3d8 thunder, DC 13 Con for half) while Dale holds the door, and then they both
  hide behind the still.

**Resolved when:** the coyotes are dead or flee. Saving the still with its batch intact removes 1
Wreckage, and Dale owes the party.

**Scene Backdrop.** Theater of the mind. Sears again, the same bay doors the wolves came through.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, completely empty and uninhabited, the inside of a 1990s department store auto center garage at night, tire racks, hydraulic car lifts, half-open roll-up garage bay doors with darkness outside, a homemade copper moonshine still with barrels and glass jugs barricaded behind workbenches
```

![Scene: Sears, Again](../assets/images/encounters/open-season/node-e.png)

### Node F — Moonmaw Comes In

**Situation:** Every coyote in the night stops laughing at once. Then one laugh, deeper than the
rest, comes from the *inside* of the mall, from the fountain court. **Moonmaw** has slipped in
through a skylight while the party was busy. Agent switches every monitor to a nature-documentary
lower-third: *APEX PREDATOR. LOCAL DIET: GOOSE.*

**What happens:** any front the party never visited adds **+2 Wreckage** now. Any coyote still alive
and not sealed in goes to the fountain court. Give the party one round to react: a dash, a spell, a
shout to the militia. → Node G.

**Scene Backdrop.** Theater of the mind. Moonmaw is already inside.

```
epic fantasy concept art matte painting, rich painterly brushwork, dramatic moody lighting, wide composition, completely empty and uninhabited, the two-story fountain court of a 1990s indoor shopping mall at night seen from the upper balcony, a shattered skylight with a full moon above, the huge shadow of a coyote stretched across the tiles below, a glowing violet crystal pylon standing in the fountain, vegetable garden planters around the fountain
```

![Scene: Moonmaw Comes In](../assets/images/encounters/open-season/node-f.png)

### Node G — The Fountain Court

**Situation:** The two-story fountain well, the Pylon standing in it, Carol on the fountain's rim
shouting at a coyote the size of a pickup truck, and whatever's left of the flock. Moonmaw circles
the upper balcony, then drops.

**Approaches:**
- *Fight* — combat: **Moonmaw** plus every coyote still loose (at least 1; if every front was
  cleared, Moonmaw comes alone with 1 coyote). Militia on the balconies.
- *Hold the Pylon* — while a PC or ally stands in the fountain, the Wreckage 8 demerit can't
  happen. Any creature in the fountain basin is in difficult terrain (knee-deep water and pennies).
- *Get Carol out* — DC 10 Athletics to grab a struggling, furious goose; DC 15 Persuasion to talk
  her into leaving (she will not want to). Carol can fly 30 feet as a reaction once.
- *Break the pack* — DC 15 Intimidation, once Moonmaw is bloodied, as an action. Success: every
  normal coyote flees. Moonmaw fights on alone.
- *Out-trick the trickster* — the coyotes mimic voices. Mitch the mime can play a silent decoy, or
  anyone can throw a voice (DC 15 Deception or *Minor Illusion*). Success: Moonmaw wastes its next
  turn on the fake and is open to attack (advantage on attacks against it until its next turn).

**Wreckage keeps rising during G.** At the end of each round in which a coyote is not engaged by a
PC or ally, +1 Wreckage.

**Battlemap Prompt.**

```
Top-down tabletop battlemap, straight overhead angle, evenly lit with no
hard directional shadows obscuring terrain, clean enough to drop a grid
over without losing readability. No characters, miniatures, or tokens in
the scene — terrain and set dressing only. Mundane Earth terrain, indoors:
the fountain court of a 1990s indoor shopping mall seen from directly above,
worn beige tile floor, a large round raised stone fountain in the center
filled with shallow bright blue water and scattered coins, a tall glowing
crystal pylon standing in the water at the middle of the fountain, small
vegetable garden beds and planters that survivors have planted on the
tiles around the fountain, wooden benches, storefronts with closed metal
security grilles along the edges, scattered white feathers and broken
skylight glass on the tiles.
```

![Battlemap: The Fountain Court](../assets/images/encounters/open-season/the-fountain-court.png)


### Ending: Home Field Advantage

*Moonmaw dies or breaks, Wreckage 0-3.* The mall stands. Agent is delighted, awards the
**[Thorn Belt of the Hollow World](../items/thorn-belt-of-the-hollow-world.md)** as the *"Home Defense
Bonus,"* and pulls a clip of the clan that made it so the audience can see what the party might be
up against later (see the item's DM notes). The militia's morale is sky-high, and the refugees
who stayed have a story about the night the Gander protected its own. **Moonmaw's Fang** can be
salvaged from the body.

### Ending: We Held, Mostly

*Moonmaw dies or breaks, Wreckage 4-8.* The mall stands, but read back the list of what was lost.
Agent still awards the Thorn Belt, but sarcastically (*"For effort. Five out of ten."*). The next
session starts with repairs, and with refugees who are quietly asking whether Briarwood is safe.
Moonmaw's Fang can be salvaged.

### Ending: One Goose Short

*Wreckage reached 9.* A goose is gone: one of the flock, or Carol if no one guarded her. If Moonmaw
dies anyway, a captured flock goose can be found alive in its mouth (Carol, if taken, is not
dead; she's been carried off into the dark, and that's a hook). Agent **does not** award the Thorn
Belt. Instead it puts the belt on Moonmaw's pack as a bounty for the rematch: *"Whoever brings
home our goose gets the prize."* If Moonmaw dies here, the fang and the belt are both on its body.

### Ending: The Hunt Goes Out

*Moonmaw flees while badly hurt (it runs below a quarter of its hit points).* The mall is safe
for tonight. Agent awards the Thorn Belt if Wreckage is 8 or less. Moonmaw's fang snaps off in
someone's shield or the fountain rim and is left on the tile. Its **Run It to Ground** works on
Moonmaw immediately, which is a built-in rematch and an opener for Session 13.

## Complication Bank

- **The voice of a friend.** A coyote calls in Phil's, Ironquill's or Carol's voice from somewhere
  the party can't see. A DC 15 Insight check tells it apart.
- **A refugee child chases a goose** into the parking lot.
- **The gnomes want out.** A [Hush Concord](../world/factions/the-hush-concord.md) gnome in the
  basement prison offers to help in exchange for release. They're actually useful with wind magic,
  and actually untrustworthy.
- **Suzanne steps up.** [Suzanne Somers](../world/npcs/suzanne-somers.md) shows whatever's left of
  the Mall Queen power for one round: one coyote is knocked prone and frightened. Use it if the
  party is losing a front, then let the table wonder about it.
- **A stray Recall effect.** The Recall's green static still clings to the party. Once, at the DM's
  call, a PC blinks 30 feet to a spot they can see, like the elevator dropping them off again.
- **Agent wants a close-up.** A camera drone dives for a better angle and blocks a doorway for a
  round.
- **The Bahamut converts' prayer.** They try a draconic prayer in the Gander's name. DC 10
  Religion from a PC to lead it: all allies within 30 ft gain 1d4 temporary hit points.
- **A rat ambush gone right.** The ratkin bring out the giant-rat jerky (Session 2's surprisingly
  excellent meat). One PC eats and gets the effects of a *Hero's Feast* for this fight only.

## Combat Notes

Balanced for 4 level-5 PCs. Each front fight (2 coyotes) is a low-to-moderate fight; Node G with
Moonmaw plus 1-2 coyotes is high. The party will have spent resources across fronts, and the
allies make up for some of that.

- **Aether Coyote (CR 1, 200 XP).** Large monstrosity, **AC** 13, **HP** 39 (6d10+6),
  **Speed** 50 ft. STR 15 DEX 16 CON 13 INT 6 WIS 13 CHA 8. **Skills** Perception +3, Stealth +5.
  **Senses** darkvision 60 ft., passive Perception 13.
  - **Pack Tactics.** Advantage on an attack if an ally is within 5 feet of the target.
  - **Goose Hunter.** Advantage on attacks against geese and goose-folk (yes, Geezus).
  - **Mimicry.** Mimics voices and animal sounds it has heard. DC 13 Insight to tell it's fake.
  - **Bite.** +5, reach 5 ft., 2d6+3 piercing. If the target is Medium or smaller, it is grappled
    (escape DC 13).
  - **Static Skip (Recharge 5-6, bonus action).** Teleports up to 30 ft. to a space it can see,
    leaving a smear of mold-green static.
- **Moonmaw, Coyote Alpha (CR 5, 1,800 XP).** Huge monstrosity, **AC** 15, **HP** 110 (13d12+26),
  **Speed** 50 ft. STR 19 DEX 16 CON 15 INT 8 WIS 14 CHA 12. **Saves** Dex +6, Wis +5.
  **Skills** Perception +5, Stealth +6, Deception +4. **Senses** darkvision 60 ft., passive
  Perception 15.
  - **Pack Tactics**, **Goose Hunter**, **Mimicry** as above.
  - **Multiattack.** Two Bite attacks, or one Bite and one Howl.
  - **Bite.** +7, reach 10 ft., 2d8+4 piercing plus 1d6 force. Large or smaller targets are
    grappled (escape DC 15); while grappling one creature it can't bite another.
  - **Laughing Howl.** Each creature of its choice within 30 ft. that can hear it: DC 13 Wisdom save
    or frightened until the end of its next turn.
  - **Static Skip (Recharge 4-6, bonus action).** As the coyote, and it can take a grappled creature
    with it.
  - **Moon Rattle (when first bloodied).** 15-ft. burst centred on it: DC 13 Constitution save, 3d6
    force damage, half on a success. Every monitor in range blows out.
  - **Trickster's Exit.** Below 28 HP (a quarter), it uses Static Skip to flee if it can. The pack
    breaks with it.
- **Militia Help.** Instead of statblocks, once per round on initiative count 10 the militia does
  **one** thing at a front where at least some of them are present: deal 2d6 damage to a coyote,
  or give one PC advantage on their next attack, or pull a civilian clear (no check). Ironquill on
  his own counts as a **Knight** (Monster Manual) if the DM wants him on the map.
- **Party disadvantage factors:** the party walks in from the Underspill. Agent's Recall is not a
  rest. Ask whether anyone took a short rest on the Ore Lift ride; if they argue for one, allow it
  only if they skip a Node B action.
- **What ends a fight without a kill:** coyotes flee below half HP if they can see no other coyote.
  The pack breaks when Moonmaw breaks or flees. Fire and loud noise drive normal coyotes off for a
  round.
- **Rewards:**
  - **[Moonmaw's Fang](../items/moonmaw-fang.md)** — salvaged from Moonmaw's jaw (or found on the
    tile if it flees). Persistent, Uncommon.
  - **[Thorn Belt of the Hollow World](../items/thorn-belt-of-the-hollow-world.md)** — Agent's
    *Home Defense Bonus* on any ending except **One Goose Short**, where it becomes a bounty on
    Moonmaw. Rare, attunement.
  - **Aether Coyote pelts** — mundane, but warm; Jack can make something of them as a long-term
    project if he likes.

---

[← Back to encounters index](README.md)
