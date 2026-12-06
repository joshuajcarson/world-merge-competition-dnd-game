#!/usr/bin/env python3
"""Self-check for the simulator and the PC extractor. Run from the repo root:
    python tools/sim/test_sim.py
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim  # noqa: E402

# dice and odds
assert sim.parse_dice("2d6+3") == (2, 6, 3)
assert sim.parse_dice("1d8 - 1") == (1, 8, -1)
assert sim.parse_dice("5") == (0, 0, 5)
assert sim.avg((2, 6, 3)) == 10
assert abs(sim.p_hit(5, 15) - 0.55) < 1e-9
assert sim.p_hit(30, 10) == 0.95 and sim.p_hit(-10, 30) == 0.05
assert sim.p_hit(5, 15, 1) > sim.p_hit(5, 15) > sim.p_hit(5, 15, -1)
assert all(sim.roll((2, 6, 0), gwf=True) >= 6 for _ in range(200))
assert sim.aoe_targets({"shape": "Sphere", "size": "10 foot radius"}) == 3
assert sim.aoe_targets({}) == 1

# monster statblock parsing
chef = sim.Monster("the-head-chef")
assert chef.ac == 15 and chef.max_hp == 75 and chef.starving and chef.fey
lance = next(s for s in chef.specials if s["name"].startswith("Moonlit Lance"))
assert lance["dc"] == 13 and lance["save"] == "con" and lance["recharge"] == 5 and lance["dmg"] == (3, 10, 0)
net = next(s for s in sim.Monster("moon-elf-netter").specials if s["name"] == "Net")
assert net["cond"] == "restrained" and net["escape"] == 12
cleaver = sim.Monster("moon-elf-butcher").attacks[0]
assert cleaver["dmg2"] == (2, 6, 0) and cleaver["dmg2_if"] == "restrained"

# PC profiles: the numbers read off the Roll20 sheets on 2026-12-06; Gesus from his new sheet 'Gesus Christ 2 (He is Risen)' (update when the sheets change)
SHEET = {"jack-mercer": (48, 19), "mitch-saddlerash": (41, 17), "phil-bernard": (54, 17), "sesug-tsirch": (38, 17)}
profs = {p["slug"]: p for p in sim.load_party()}
for slug, (hp, ac) in SHEET.items():
    if slug in profs:
        assert (profs[slug]["hp_max"], profs[slug]["ac"]) == (hp, ac), (slug, profs[slug]["hp_max"], profs[slug]["ac"])

assert not any(a["name"] == "Deflect Attack" for p in profs.values() for a in p["attacks"])

# a trivial fight is won, an impossible one is lost
easy = {"id": "x", "waves": [{"round": 1, "foes": {"shadow-fae-picket": 1}}]}
hard = {"id": "y", "waves": [{"round": 1, "foes": {"the-head-chef": 12}}]}
rng = random.Random(1)
party = list(profs.values())
assert all(sim.Fight(easy, [sim.PC(p) for p in party], [], {"fights_left": 1, "spent": {}}, rng).run() == "win" for _ in range(50))
assert all(sim.Fight(hard, [sim.PC(p) for p in party], [], {"fights_left": 1, "spent": {}}, rng).run() == "tpk" for _ in range(20))

# levers: a capped well stops later waves
capped = {"id": "z", "waves": [{"round": 1, "foes": {"shadow-fae-picket": 2}},
                               {"round": 3, "from": "moonwell", "foes": {"the-head-chef": 5}}],
          "levers": [{"name": "cap", "priority": True, "dc": 1, "bonus": 30, "effect": "cancel_waves", "source": "moonwell"}]}
f = sim.Fight(capped, [sim.PC(p) for p in party], [], {"fights_left": 1, "spent": {}}, rng)
assert f.run() == "win" and not any(m.slug == "the-head-chef" for m in f.foes)

# ranged attacks with an enemy adjacent are at disadvantage; a hunter in melee draws its shortsword
f = sim.Fight(easy, [sim.PC(p) for p in party], [], {"fights_left": 1, "spent": {}}, rng)
f.round = 1
hunter, pc = sim.Monster("moon-elf-hunter"), f.party[0]
f.foes.append(hunter)
assert f.attack_adv(hunter, pc, melee=False) == 0
f.make_attack(pc, hunter, 0, (1, 1, 0))
assert hunter in f.adjacent_foes(pc) and f.attack_adv(hunter, pc, melee=False) == -1
f.round = 3
assert f.attack_adv(hunter, pc, melee=False) == 0

# Mitch fights up front, and Bardic Inspiration brings an Unarmed Strike (Agile Strikes)
if "mitch-saddlerash" in profs:
    strikes = 0
    for _ in range(20):
        f = sim.Fight(easy, [sim.PC(p) for p in party], [], {"fights_left": 1, "spent": {}}, rng)
        mitch = next(x for x in f.party if x.slug == "mitch-saddlerash")
        assert mitch.front
        f.round = 1
        f.foes.append(sim.Monster("the-head-chef"))
        f.pc_turn(mitch)
        strikes += f.log[("used", "mitch-saddlerash", "Agile Strikes")]
    assert strikes > 0

# compare.py edits and dials.py placement
import compare, dials  # noqa: E402
spec = {"fights": [{"id": "A", "waves": [{"round": 1, "foes": {"h": 3, "p": 2}}, {"round": 2, "foes": {"h": 4}}]},
                   {"id": "B", "rest_chance": 0.5, "waves": [{"round": 1, "foes": {"p": 1}}]}]}
v = compare.apply(spec, [{"fight": "*", "wave": "start", "foe": "h", "add": -2}, {"fight": "B", "set": {"rest_chance": 1}},
                         {"fight": "A", "wave": 2, "foe": "h", "to": 0}])
assert v["fights"][0]["waves"][0]["foes"] == {"h": 1, "p": 2} and v["fights"][0]["waves"][1]["foes"] == {}
assert v["fights"][1]["rest_chance"] == 1 and spec["fights"][0]["waves"][0]["foes"]["h"] == 3
assert dials.with_count(spec["fights"][0], 0, "p", 0)["waves"][0]["foes"] == {"h": 3}
md = """### Node A — X

**Composition (Low):**
- *Start:* 3 h.

After.

**Exit:** on.

### Node B — Y

**Exit:** end.
"""
md = dials.insert(md, "Node A", "<!-- sim-dials:A -->T1<!-- /sim-dials -->", "A")
md = dials.insert(md, "Node B", "<!-- sim-dials:B -->T<!-- /sim-dials -->", "B")
md = dials.insert(md, "Node A", "<!-- sim-dials:A -->T2<!-- /sim-dials -->", "A")
assert md.index("3 h.") < md.index("T2") < md.index("After.") and "T1" not in md
assert md.index("Node B") < md.index("-->T<") < md.index("**Exit:** end.")

print("ok")
