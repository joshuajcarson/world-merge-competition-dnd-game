#!/usr/bin/env python3
"""Monte Carlo encounter simulator: the party (tools/sim/pcs/*.json, from the Roll20 sheets) plays an
encounter spec (tools/sim/encounters/*.yaml) many times, carrying HP, slots and resources from fight
to fight, and reports what is too hard, too easy, or swingy. Run from the repo root:
    python tools/sim/sim.py tools/sim/encounters/the-holdout.yaml -n 1000
    python tools/sim/sim.py SPEC -n 1000 --out report.md --seed 1

It is a model, not a table. No grid: anyone can reach anyone, melee monsters prefer the party's
front line, an area spell hits a few foes by its size. Monsters come from tools/roll20/npcs/*.json
(the same statblocks Roll20 gets). What it can't play (a spell, a trait) is listed under
"Not modelled" in the report, so you can see how much of the fight it skipped.
"""
import argparse
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NPCS = ROOT / "tools" / "roll20" / "npcs"
PCS = HERE / "pcs"
ABBR = ["str", "dex", "con", "int", "wis", "cha"]
FULL = {"strength": "str", "dexterity": "dex", "constitution": "con", "intelligence": "int", "wisdom": "wis", "charisma": "cha"}
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
MAX_ROUNDS = 15
MELEE_CAP = 3        # shortcut: no grid, so at most this many melee foes can be on one target in a round
APPROACH = 1         # melee foes spend their first turn closing in (they start or spawn some way off)

# ---------------------------------------------------------------------------------------------- dice
DICE_RE = re.compile(r"^\s*(\d*)d(\d+)\s*([+-]\s*\d+)?\s*$")


def parse_dice(s):
    """'2d6+3' -> (2, 6, 3); '5' -> (0, 0, 5); '' -> (0, 0, 0)."""
    s = str(s or "").replace(" ", "")
    if not s:
        return (0, 0, 0)
    m = DICE_RE.match(s)
    if m:
        return (int(m[1] or 1), int(m[2]), int((m[3] or "0").replace(" ", "")))
    return (0, 0, int(s))


def roll(dice, crit=False, gwf=False, rng=random):
    n, size, bonus = dice
    n = n * 2 if crit else n
    total = 0
    for _ in range(n):
        r = rng.randint(1, size)
        total += max(r, 3) if gwf else r     # 2024 Great Weapon Fighting: treat 1s and 2s as 3s
    return total + bonus


def avg(dice):
    n, size, bonus = dice
    return n * (size + 1) / 2 + bonus


def d20(adv=0, rng=random):
    a, b = rng.randint(1, 20), rng.randint(1, 20)
    return max(a, b) if adv > 0 else min(a, b) if adv < 0 else a


def p_hit(to_hit, ac, adv=0):
    p = min(0.95, max(0.05, (21 - (ac - to_hit)) / 20))
    return 1 - (1 - p) ** 2 if adv > 0 else p * p if adv < 0 else p


def p_fail(dc, bonus, adv=0):
    p = min(1.0, max(0.0, (dc - 1 - bonus) / 20))
    return p * p if adv > 0 else 1 - (1 - p) ** 2 if adv < 0 else p


def aoe_targets(aoe):
    """shortcut: no grid, so an area hits a number of foes by its size; upgrade with positions if it matters."""
    if not aoe:
        return 1
    size = int((re.findall(r"\d+", str(aoe.get("size", ""))) or [5])[0])
    shape = str(aoe.get("shape", "")).lower()
    if shape in ("sphere", "emanation", "cylinder"):
        n = 1 + size // 5
    elif shape == "line":
        n = max(2, size // 15)
    elif shape == "cone":
        n = max(2, size // 5)
    else:                                   # cube / square
        n = max(1, size // 5)
    return min(n, 5)


# ----------------------------------------------------------------------------------------- creatures
class Unit:
    def __init__(self, name, side):
        self.name, self.side = name, side
        self.cond = {}            # condition -> source unit (or True)
        self.conc = None          # (spell name, [affected units]) this unit concentrates on
        self.temp = 0
        self.dead = self.fled = False
        self.downed = False
        self.ds_ok = self.ds_fail = 0
        self.stable = False
        self.reaction = True
        self.adv_vs = set()       # units this one has advantage against (Vow of Enmity)
        self.bless = False
        self.marked = None        # Hunter's Mark target
        self.insp = 0             # Bardic Inspiration die size held
        self.mock = False         # Vicious Mockery: disadvantage on next attack
        self.taunt = None         # Thunder Pulse: disadvantage vs anyone but this unit
        self.extra_dmg = 0        # per-turn rider (Heavenly Wings); rounds left in extra_rounds
        self.extra_rounds = 0
        self.dmg_dealt = 0
        self.turns = 0

    @property
    def up(self):
        return not (self.dead or self.fled or self.downed)

    def can_act(self):
        return self.up and not ({"incapacitated", "paralyzed", "charmed_hp"} & set(self.cond))

    @property
    def bloodied(self):
        return self.hp <= self.max_hp / 2


def mon_save(stats, ab):
    return (stats["abilities"].get(ab, 10) - 10) // 2 + int(str(stats.get("saves", {}).get(ab, "0")).replace("+", "") or 0) \
        if ab in stats.get("saves", {}) else (stats["abilities"].get(ab, 10) - 10) // 2


class Monster(Unit):
    def __init__(self, slug, side="foe", label=None):
        st = load_npc(slug)
        super().__init__(label or st["name"], side)
        self.slug, self.st = slug, st
        ac = st["ac"]
        self.ac = ac["value"] if isinstance(ac, dict) else int(ac)
        self.max_hp = self.hp = int(st["hp"]["average"])
        self.saves = {a: mon_save(st, a) if a not in st.get("saves", {}) else int(str(st["saves"][a]).replace("+", ""))
                      for a in ABBR}
        self.init_bonus = (st["abilities"]["dex"] - 10) // 2
        text = " ".join(t["name"] + " " + t.get("desc", "") for t in st.get("traits", [])).lower()
        self.fey = "advantage on saving throws against being charmed" in text
        self.starving = "advantage on attack rolls against bloodied" in text
        self.pack = "pack tactics" in text
        self.plate_up = "plate up" in text
        self.attacks, self.specials, self.multi = [], [], None
        for a in st.get("actions", []):
            at, desc = a.get("attack"), a.get("desc", "")
            if a["name"].lower() == "multiattack":
                self.multi = desc
            elif at:
                dmg2 = parse_dice(at.get("dmg2")) if at.get("dmg2") else None
                cond2 = "restrained" if dmg2 and "restrained target" in desc.lower() else None
                self.attacks.append({"name": a["name"], "to_hit": int(str(at["tohit"]).replace("+", "")),
                                     "dmg": parse_dice(at["dmg1"]), "dmg2": dmg2, "dmg2_if": cond2,
                                     "ranged": at.get("type", "").lower().startswith("ranged") or "range" in at.get("distance", "")})
            else:
                sp = parse_special(a["name"], desc)
                if sp:
                    self.specials.append(sp)
        self.recharge = {s["name"]: True for s in self.specials if s.get("recharge")}
        self.used = set()
        self.melee = not any(a["ranged"] for a in self.attacks)     # no ranged option: must close in


def parse_special(name, desc):
    """A non-attack action with a save: 'DC 13 Constitution save: 16 (3d10) radiant, half on a success'."""
    m = re.search(r"DC (\d+) (\w+) sav", desc)
    if not m:
        if re.search(r"regains (\d+d\d+ ?[+-]? ?\d*) hit points", desc):
            return {"name": name, "heal": parse_dice(re.search(r"regains (\d+d\d+ ?[+-]? ?\d*) hit", desc)[1]),
                    "once": "1/fight" in name.lower()}
        return None
    dmg = re.search(r"\((\d+d\d+(?: ?[+-] ?\d+)?)\)", desc)
    cond = next((c for c in ("restrained", "frightened", "prone", "paralyzed", "blinded", "poisoned", "incapacitated")
                 if c in desc.lower()), None)
    rc = re.search(r"recharge (\d)", name.lower())
    shape = re.search(r"(\d+)-foot (line|cone|radius|cube|sphere|emanation)", desc)
    esc = re.search(r"escape DC (\d+)", desc)
    return {"name": name, "dc": int(m[1]), "save": FULL.get(m[2].lower(), "dex"),
            "dmg": parse_dice(dmg[1]) if dmg else None, "half": "half" in desc.lower(),
            "cond": cond, "escape": int(esc[1]) if esc else int(m[1]),
            "recharge": int(rc[1]) if rc else None,
            "aoe": {"shape": shape[2], "size": shape[1]} if shape else None}


_npc_cache = {}


def load_npc(slug):
    if slug not in _npc_cache:
        p = NPCS / f"{slug}.json"
        if not p.exists():
            sys.exit(f"unknown creature '{slug}': no {p.relative_to(ROOT)} (add it with build_npcs.py)")
        _npc_cache[slug] = json.loads(p.read_text(encoding="utf8"))
    return _npc_cache[slug]


# Spells/features the PC brain knows how to use. Anything else on a sheet is listed as not modelled.
KNOWN = {"Bless", "Hold Person", "Hypnotic Pattern", "Healing Word", "Cure Wounds", "Prayer of Healing", "Shield",
         "Shield of Faith", "Aid", "Hunter's Mark", "Divine Smite", "Faerie Fire", "Heroism", "False Life",
         "Shatter", "Thunderwave", "Stunning Strike", "Dissonant Whispers", "Vicious Mockery", "Magic Missile", "Phantasmal Force",
         "Bane"}
UTILITY = {"Mending", "Guidance", "Detect Magic", "Mage Hand", "Feather Fall", "Message", "Minor Illusion", "Light",
           "Find Steed", "Misty Step", "Enlarge/Reduce", "Mirror Image", "Grease", "Web", "Command"}


class PC(Unit):
    def __init__(self, prof):
        super().__init__(prof["name"], "pc")
        self.p = prof
        self.slug = prof["slug"]
        self.max_hp = self.hp = prof["hp_max"]
        self.ac, self.saves, self.init_bonus = prof["ac"], prof["saves"], prof["initiative"]
        self.slots = {int(k): v for k, v in prof["slots"].items()}
        self.max_slots = dict(self.slots)
        self.res = {k: v["max"] for k, v in prof["resources"].items()}
        self.hd = prof["hit_dice"]
        self.hd_die = parse_dice("1" + prof["hit_die"])
        feats = set(prof["features"])
        cls = prof["class"]
        self.n_attacks = 2 if "Extra Attack" in feats else 1
        self.spells = prof["spells"]
        self.lucky = "Lucky" in feats
        self.monk = cls == "Monk"
        self.paladin = cls == "Paladin"
        self.res.setdefault("Defensive Field", prof["pb"] if prof.get("subclass") == "Armorer" else 0)
        weapons = [a for a in prof["attacks"] if a["kind"] in ("melee", "ranged") and a["to_hit"] is not None
                   and a["damage"] and a["damage"][0]["dice"]]
        self.weapon = max(weapons, key=lambda a: p_hit(a["to_hit"], 14) * sum(avg(parse_dice(d["dice"])) + d["bonus"] for d in a["damage"]))
        self.front = self.weapon["kind"] == "melee"
        self.saveatk = {a["name"]: a for a in prof["save_attacks"]}
        self.heals = {h["name"]: h for h in prof["heals"]}
        self.base_ac = self.ac

    def heal_dice(self, key):
        h = next((v for k, v in self.heals.items() if k.startswith(key)), None)
        return parse_dice(h["dice"] + (f"+{h['bonus']}" if h["bonus"] >= 0 else str(h["bonus"]))) if h and h["dice"] else None

    def slot_at_least(self, lvl):
        for l in sorted(self.slots):
            if l >= lvl and self.slots[l] > 0:
                return l
        return None


# -------------------------------------------------------------------------------------------- combat
class Fight:
    def __init__(self, spec, party, allies, ctx, rng):
        self.spec, self.rng, self.ctx = spec, rng, ctx
        self.party = [p for p in party if not p.dead]
        self.allies = [a for a in allies if a.up]
        self.foes = []
        self.round = 0
        self.log = Counter()
        self.flee = spec.get("flee", {})
        self.waves = [dict(w) for w in spec.get("waves", [])]
        for w in self.waves:
            w.setdefault("from", "start")
        self.cancelled = set()      # wave sources capped
        self.halved = Counter()
        self.ended = None
        self.boss_slug = spec.get("boss")
        self.boss = None
        self.levers = []
        for lv in spec.get("levers", []):
            if rng.random() < lv.get("chance", 1.0):
                self.levers.append(dict(lv, done=0))
        self.surprise = any(lv.get("effect") == "surprise" for lv in self.levers)
        self.levers = [lv for lv in self.levers if lv.get("effect") != "surprise"]
        self.hunted = spec.get("hunted", False)
        self.engaged = Counter()
        self.touch = {}       # frozenset({a, b}) -> last round a melee attack passed between them

    # -- helpers
    def adjacent_foes(self, u):
        """Enemies in melee with u: one of them made or took a melee attack with u this round or last."""
        # shortcut: no grid, so 'adjacent' = recent melee exchange; nobody steps away to shoot
        return [v for v in self.enemies(u) if self.round - self.touch.get(frozenset((u, v)), -9) <= 1]

    def side_of(self, u):
        return "party" if u.side in ("pc", "ally") else "foe"

    def enemies(self, u):
        if self.side_of(u) == "party":
            return [f for f in self.foes if f.up]
        return [x for x in self.party + self.allies if x.up]

    def friends(self, u):
        return self.party + self.allies if self.side_of(u) == "party" else self.foes

    def spawn(self, wave):
        new = []
        for slug, n in wave["foes"].items():
            n = int(n)
            if self.halved[wave["from"]]:
                n = math.ceil(n / (2 ** self.halved[wave["from"]]))
            for _ in range(n):
                m = Monster(slug)
                m.init = d20(rng=self.rng) + m.init_bonus
                self.foes.append(m)
                new.append(m)
                if slug == self.boss_slug and self.boss is None:
                    self.boss = m
        return new

    def damage(self, src, tgt, amount, kind="", crit=False):
        if amount <= 0 or not tgt.up:
            return 0
        if isinstance(tgt, PC) and kind in tgt.p["resistances"]:
            amount //= 2
        absorbed = min(tgt.temp, amount)
        tgt.temp -= absorbed
        amount -= absorbed
        tgt.hp -= amount
        if src is not None:
            src.dmg_dealt += amount + absorbed
            self.log[("dmg", src.side, getattr(src, "slug", src.name))] += amount + absorbed
        # charm from Hypnotic Pattern ends on damage
        tgt.cond.pop("charmed_hp", None)
        if tgt.conc and amount > 0:
            dc = max(10, amount // 2)
            if d20(rng=self.rng) + tgt.saves["con"] + (2 if tgt.bless else 0) < dc:
                self.drop_conc(tgt)
        if tgt.hp <= 0:
            if isinstance(tgt, PC):
                if -tgt.hp >= tgt.max_hp:
                    tgt.dead = True
                    self.log["pc_dead"] += 1
                else:
                    tgt.downed = True
                    self.log["pc_down"] += 1
                tgt.hp = 0
                tgt.ds_ok = tgt.ds_fail = 0
                tgt.stable = False
                self.drop_conc(tgt)
            else:
                tgt.dead = True
                self.drop_conc(tgt)
            if self.side_of(tgt) == "party":                    # Plate Up: the boss feeds when one of ours drops
                for f in self.foes:
                    if f.up and f.plate_up:
                        f.temp = max(f.temp, 10)
        return amount

    def drop_conc(self, u):
        if not u.conc:
            return
        spell, targets = u.conc
        for t in targets:
            if spell == "Bless":
                t.bless = False
            elif spell == "Hold Person":
                t.cond.pop("paralyzed", None)
            elif spell == "Hypnotic Pattern":
                t.cond.pop("charmed_hp", None)
            elif spell == "Faerie Fire":
                t.cond.pop("outlined", None)
            elif spell == "Shield of Faith":
                t.ac = t.base_ac
            elif spell == "Hunter's Mark":
                u.marked = None
        u.conc = None

    def attack_adv(self, att, tgt, melee=True):
        adv = 0
        if tgt.cond.get("restrained") or tgt.cond.get("paralyzed") or tgt.cond.get("stunned") or tgt.cond.get("outlined") or tgt.cond.get("prone") and melee:
            adv += 1
        if tgt in att.adv_vs:
            adv += 1
        if isinstance(att, Monster) and (att.starving and tgt.bloodied or att.pack and sum(1 for f in self.foes if f.up and f is not att) > 0):
            adv += 1
        dis = 0
        if not melee and self.adjacent_foes(att):        # ranged attack with an enemy next to you
            dis += 1
        if att.cond.get("restrained") or att.cond.get("frightened") or att.cond.get("prone"):
            dis += 1
        if att.mock:
            dis += 1
            att.mock = False
        if att.taunt is not None and att.taunt is not tgt and att.taunt.up:
            dis += 1
        return 1 if adv and not dis else -1 if dis and not adv else 0

    def make_attack(self, att, tgt, to_hit, dmg, kind="", melee=True, gwf=False, extra=None, riders=True):
        """One attack roll. Returns damage dealt (or -1 on a miss)."""
        adv = self.attack_adv(att, tgt, melee)
        if melee:
            self.touch[frozenset((att, tgt))] = self.round
        r = d20(adv, self.rng)
        bonus = to_hit + (self.rng.randint(1, 4) if att.bless else 0)
        crit = r == 20 or (tgt.cond.get("paralyzed") and melee and r > 1)
        hit = crit or (r != 1 and r + bonus >= tgt.ac)
        if not hit and r != 1 and isinstance(att, PC):
            if att.insp and r + bonus + att.insp >= tgt.ac:        # Bardic Inspiration turns a near miss
                hit, att.insp = True, 0
            elif att.lucky and att.res.get("Luck Points", 0) > 0 and tgt.ac - (r + bonus) <= 8:
                att.res["Luck Points"] -= 1
                r2 = self.rng.randint(1, 20)
                crit = r2 == 20
                hit = crit or (r2 != 1 and r2 + bonus >= tgt.ac)
        # reactions that turn a hit into a miss
        if hit and not crit and isinstance(tgt, PC) and tgt.reaction and "Shield" in tgt.spells and \
                r + bonus < tgt.ac + 5 and tgt.slot_at_least(1) and (tgt.hp < tgt.max_hp * 0.6 or tgt.slots.get(1, 0) > 1):
            tgt.slots[tgt.slot_at_least(1)] -= 1
            tgt.reaction = False
            tgt.ac += 5
            tgt.cond["shield_spell"] = True
            hit = False
            self.log[("used", tgt.slug, "Shield")] += 1
        if not hit:
            return -1
        total = roll(dmg, crit, gwf, self.rng) + (extra or 0)
        if isinstance(tgt, PC) and tgt.p.get("deflect") and tgt.reaction and total > 6:    # Deflect Attacks
            dfl = tgt.p["deflect"]
            red = roll(parse_dice(dfl["dice"]), rng=self.rng) + dfl["bonus"]
            tgt.reaction = False
            total = max(0, total - red)
            self.log[("used", tgt.slug, "Deflect Attacks")] += 1
        return self.damage(att, tgt, total, kind, crit) if total > 0 else 0

    def save(self, tgt, ab, dc, charm=False):
        adv = 1 if charm and isinstance(tgt, Monster) and tgt.fey else 0
        if ab == "dex" and tgt.cond.get("restrained"):
            adv -= 1
        bonus = tgt.saves.get(ab, 0) + (self.rng.randint(1, 4) if tgt.bless else 0)
        if (tgt.cond.get("paralyzed") or tgt.cond.get("charmed_hp") or tgt.cond.get("stunned")) and ab in ("str", "dex"):
            return False
        return d20(adv, self.rng) + bonus >= dc

    # -- the round loop
    def run(self):
        order = []
        for u in self.party + self.allies:
            u.init = d20(rng=self.rng) + u.init_bonus + (100 if self.surprise else 0)
        self.spawn_due(1)
        while True:
            self.round += 1
            if self.round > 1:
                self.spawn_due(self.round)
            self.engaged = Counter()
            order = sorted([u for u in self.party + self.allies + self.foes if not (u.dead or u.fled)],
                           key=lambda u: -u.init)
            for u in order:
                if self.ended:
                    break
                if u.dead or u.fled:
                    continue
                if self.surprise and self.round == 1 and self.side_of(u) == "foe":
                    continue
                u.reaction = True
                if "shield_spell" in u.cond:
                    u.ac -= 5
                    del u.cond["shield_spell"]
                if isinstance(u, PC):
                    self.pc_turn(u)
                else:
                    self.monster_turn(u)
                self.check_end()
            if self.ended:
                break
            if self.round >= MAX_ROUNDS:
                self.ended = "timeout"
                break
        return self.ended

    def spawn_due(self, rnd):
        for w in self.waves:
            if w.get("spawned"):
                continue
            due = w["round"] if not w.get("every") else None
            if w.get("every") and rnd >= w["round"] and (rnd - w["round"]) % w["every"] == 0:
                due = rnd
            if due == rnd:
                if w["from"] in self.cancelled:
                    w["spawned"] = not w.get("every")
                    continue
                self.spawn(w)
                self.log["waves"] += 1
                if not w.get("every"):
                    w["spawned"] = True

    def pending_waves(self):
        return any(not w.get("spawned") and w["from"] not in self.cancelled for w in self.waves)

    def check_end(self):
        if not any(p.up for p in self.party):
            self.ended = "tpk"
            return
        for slug, needs in self.flee.items():
            if not any(f.up and any(f.slug.startswith(n) for n in needs) for f in self.foes):
                for f in self.foes:
                    if f.up and f.slug == slug:
                        f.fled = True
        if not any(f.up for f in self.foes) and not self.pending_waves():
            self.ended = "win"

    # -- monsters (and allied NPCs)
    def pick_target(self, m, ranged):
        pool = self.enemies(m)
        if not ranged:
            pool = [t for t in pool if self.engaged[t] < MELEE_CAP]
        if not pool:
            return None
        if self.side_of(m) == "foe" and self.hunted:
            hunted = [a for a in pool if a.side == "ally"]
            if hunted:
                pool = hunted
        if m.taunt is not None and m.taunt.up and m.taunt in pool and self.rng.random() < 0.5:
            return m.taunt
        weights = []
        for t in pool:
            w = 1.0
            if not ranged and getattr(t, "front", True):
                w *= 3
            if getattr(m, "starving", False) and t.bloodied:
                w *= 3
            if t.cond.get("restrained"):
                w *= 2
            weights.append(w)
        return self.rng.choices(pool, weights)[0]

    def monster_turn(self, m):
        m.turns += 1
        if m.cond.pop("stunned", None):
            return
        if m.cond.get("paralyzed"):
            if self.save(m, "wis", m.cond["paralyzed"]):
                m.cond.pop("paralyzed")
            return
        if not m.can_act():
            return
        for k in [k for k, v in m.recharge.items() if not v]:
            if self.rng.randint(1, 6) >= next(s["recharge"] for s in m.specials if s["name"] == k):
                m.recharge[k] = True
        if m.cond.get("restrained") and isinstance(m.cond["restrained"], int):
            if d20(rng=self.rng) + max(m.saves["str"], m.saves["dex"]) >= m.cond["restrained"]:
                m.cond.pop("restrained")
            return
        # a heal special (Sorrel's Feed) on a hurt friend
        for sp in m.specials:
            if sp.get("heal") and sp["name"] not in m.used:
                hurt = [f for f in self.friends(m) if isinstance(f, (PC, Monster)) and (f.downed or (f.up and f.hp < f.max_hp / 2))]
                if hurt:
                    t = hurt[0]
                    m.used.add(sp["name"])
                    self.heal(t, roll(sp["heal"], rng=self.rng))
                    return
        # recharge or condition specials first
        for sp in m.specials:
            if sp.get("heal"):
                continue
            if sp.get("recharge") and not m.recharge.get(sp["name"]):
                continue
            if sp["cond"] and not sp.get("dmg"):
                if any(e.cond.get(sp["cond"]) for e in self.enemies(m)):
                    continue
            t = self.pick_target(m, ranged=True)
            if t is None:
                return
            targets = [t] + self.rng.sample([e for e in self.enemies(m) if e is not t],
                                            min(len(self.enemies(m)) - 1, aoe_targets(sp["aoe"]) - 1)) if sp["aoe"] else [t]
            if sp.get("recharge"):
                m.recharge[sp["name"]] = False
            for tg in targets:
                ok = self.save(tg, sp["save"], sp["dc"])
                if sp.get("dmg"):
                    dmg = roll(sp["dmg"], rng=self.rng)
                    self.damage(m, tg, dmg // 2 if ok and sp["half"] else 0 if ok else dmg)
                if not ok and sp["cond"] and tg.up:
                    tg.cond[sp["cond"]] = sp["escape"]
            return
        n, attacks = 1, m.attacks
        if m.turns <= APPROACH and self.side_of(m) == "foe" and not any(a["ranged"] for a in m.attacks):
            return                                   # closing the distance
        if m.multi:
            mm = re.match(r"(?:\w+ makes )?(\w+) (.+?) attacks?", m.multi, re.I)
            if mm and mm[1].lower() in NUM:
                n = NUM[mm[1].lower()]
                named = [a for a in m.attacks if a["name"].lower() in mm[2].lower()]
                attacks = named or attacks
        if not attacks:
            return
        for _ in range(n):
            atk = max(attacks, key=lambda a: avg(a["dmg"]))
            ranged = atk["ranged"]
            adj, close = self.adjacent_foes(m), [a for a in attacks if not a["ranged"]]
            if ranged and adj and close:             # someone's in its face: stab them rather than shoot at disadvantage
                atk, ranged = max(close, key=lambda a: avg(a["dmg"])), False
                t = self.rng.choice(adj)
            else:
                t = self.pick_target(m, ranged=ranged)
            if t is None and not ranged:
                rng_atk = [a for a in attacks if a["ranged"]]
                if rng_atk:
                    atk, ranged = rng_atk[0], True
                    t = self.pick_target(m, ranged=True)
            if t is None:
                return
            if not ranged and _ == 0:
                self.engaged[t] += 1
            extra = roll(atk["dmg2"], rng=self.rng) if atk["dmg2"] and (not atk["dmg2_if"] or t.cond.get(atk["dmg2_if"])) else 0
            self.make_attack(m, t, atk["to_hit"], atk["dmg"], melee=not atk["ranged"], extra=extra)

    def heal(self, t, amount):
        if t.dead:
            return
        if t.downed:
            t.downed = False
            t.hp = 0
            self.log["revived"] += 1
        t.hp = min(t.max_hp, t.hp + amount)

    # -- PCs
    def pc_turn(self, p):
        p.turns += 1
        if p.downed:
            if p.stable:
                return
            r = self.rng.randint(1, 20)
            if r == 20:
                p.downed, p.hp = False, 1
            elif r >= 10:
                p.ds_ok += 1
            else:
                p.ds_fail += 2 if r == 1 else 1
            if p.ds_fail >= 3:
                p.dead, p.downed = True, False
                self.log["pc_dead"] += 1
            elif p.ds_ok >= 3:
                p.stable = True
            return
        if p.cond.get("paralyzed"):
            return
        if p.cond.get("charmed_hp") or p.cond.get("incapacitated"):
            return
        if p.extra_rounds:
            p.extra_rounds -= 1
        foes = self.enemies(p)
        action = bonus = True

        # escape a net with the action
        if p.cond.get("restrained") and isinstance(p.cond["restrained"], int):
            chk = d20(rng=self.rng) + max(p.p["mods"]["str"], p.p["mods"]["dex"]) + p.p["pb"] // 2
            if chk >= p.cond["restrained"]:
                p.cond.pop("restrained")
            action = False

        downed = [x for x in self.party if x.downed and not x.dead]
        pc = p.p
        # ---- bonus-action healing for a downed friend
        if downed and bonus:
            t = downed[0]
            if "Healing Word" in p.spells and p.slot_at_least(1):
                l = p.slot_at_least(1)
                p.slots[l] -= 1
                self.heal(t, roll(p.heal_dice("Healing Word"), rng=self.rng) + 2 * (l - 1) * 0)
                self.log[("used", p.slug, "Healing Word")] += 1
                bonus = False
            elif p.paladin and p.res.get("Lay On Hands", 0) >= 5:
                amt = min(p.res["Lay On Hands"], 10)
                p.res["Lay On Hands"] -= amt
                self.heal(t, amt)
                self.log[("used", p.slug, "Lay On Hands")] += 1
                bonus = False
        # ---- action healing if still someone down and nothing better
        downed = [x for x in self.party if x.downed and not x.dead]
        if downed and action:
            t = downed[0]
            if p.monk and p.res.get("Focus Points", 0) > 0 and p.heal_dice("Hand of Healing"):
                p.res["Focus Points"] -= 1
                self.heal(t, roll(p.heal_dice("Hand of Healing"), rng=self.rng))
                self.log[("used", p.slug, "Hand of Healing")] += 1
                action = False
            elif "Cure Wounds" in p.spells and p.slot_at_least(1):
                p.slots[p.slot_at_least(1)] -= 1
                self.heal(t, roll(p.heal_dice("Cure Wounds"), rng=self.rng))
                self.log[("used", p.slug, "Cure Wounds")] += 1
                action = False
            elif p.res.get("Healing Hands", 0) > 0:
                p.res["Healing Hands"] -= 1
                self.heal(t, sum(self.rng.randint(1, 4) for _ in range(pc["pb"])))
                self.log[("used", p.slug, "Healing Hands")] += 1
                action = False

        # ---- self-buffs with the bonus action
        if bonus and pc.get("subclass") == "Armorer" and p.bloodied and p.res.get("Defensive Field", 0) > 0 and p.temp == 0:
            p.res["Defensive Field"] -= 1
            p.temp = pc["level"]
            bonus = False
            self.log[("used", p.slug, "Defensive Field")] += 1
        if bonus and p.res.get("Celestial Revelation", 0) > 0 and self.big_fight() and foes:
            p.res["Celestial Revelation"] -= 1
            p.extra_dmg, p.extra_rounds = pc["pb"], 10
            bonus = False
            self.log[("used", p.slug, "Celestial Revelation")] += 1
        if bonus and p.paladin and self.boss and self.boss.up and p.res.get("Channel Divinity", 0) > 0 and self.boss not in p.adv_vs:
            p.res["Channel Divinity"] -= 1
            p.adv_vs.add(self.boss)
            self.log[("used", p.slug, "Vow of Enmity")] += 1
            bonus = False
        if bonus and "Hunter's Mark" in p.spells and not p.conc and foes and self.may_spend(p, 1) and not self.big_fight():
            self.spend(p, 1)
            p.conc = ("Hunter's Mark", [])
            p.marked = self.choose_target(p, foes)
            bonus = False
            self.log[("used", p.slug, "Hunter's Mark")] += 1
        footwork = "Dazzling Footwork" in pc["features"] and p.weapon["name"].startswith("Unarmed")
        if bonus and pc["class"] == "Bard" and p.res.get("Bardic Inspiration", 0) > 0 and (self.round <= 4 or footwork and foes):
            mates = [x for x in self.party if x is not p and x.up and not x.insp]
            if mates:
                p.res["Bardic Inspiration"] -= 1
                max(mates, key=lambda x: x.weapon["to_hit"]).insp = 8 if pc["level"] < 10 else 10
                bonus = False
                if footwork and foes:              # Agile Strikes: an Unarmed Strike rides along with the Inspiration
                    self.weapon_hit(p, self.choose_target(p, foes))
                    self.log[("used", p.slug, "Agile Strikes")] += 1

        # ---- the action
        if action and (foes or self.levers):
            self.pc_action(p, foes)
        # ---- monk bonus-action strikes
        foes = self.enemies(p)
        if bonus and p.monk and foes:
            n = 1
            if p.res.get("Focus Points", 0) > 0 and (self.big_fight() or len(foes) >= 3):
                p.res["Focus Points"] -= 1
                n = 2
                self.log[("used", p.slug, "Flurry of Blows")] += 1
            for _ in range(n):
                foes = self.enemies(p)
                if not foes:
                    break
                self.weapon_hit(p, self.choose_target(p, foes))

    def big_fight(self):
        """A boss is up, or the foes still to beat (here and in waves) outweigh the party's HP."""
        if self.boss and self.boss.up:
            return True
        threat = sum(f.hp for f in self.foes if f.up) + sum(
            load_npc(slug)["hp"]["average"] * int(n)
            for w in self.waves if not w.get("spawned") and w["from"] not in self.cancelled
            for slug, n in w["foes"].items())
        return threat > 1.2 * sum(p.hp for p in self.party if p.up)

    def may_spend(self, p, lvl):
        """Competent but simple: spend slots in proportion to the fights left before a long rest,
        more freely when the fight is big or the party is hurting."""
        l = p.slot_at_least(lvl)
        if l is None:
            return False
        left = sum(v for v in p.slots.values())
        reserve = 1 if any(k.startswith(("Healing Word", "Cure Wounds")) for k in p.heals) else 0
        fights_left = max(1, self.ctx["fights_left"])
        budget = math.ceil((left - reserve) / fights_left) + (2 if self.big_fight() else 0)
        spent = self.ctx["spent"].get(p.slug, 0)
        hurting = sum(x.hp for x in self.party) < 0.5 * sum(x.max_hp for x in self.party)
        return left > reserve and (spent < budget or hurting)

    def spend(self, p, lvl):
        l = p.slot_at_least(lvl)
        p.slots[l] -= 1
        self.ctx["spent"][p.slug] = self.ctx["spent"].get(p.slug, 0) + 1
        return l

    def choose_target(self, p, foes):
        """Kill what can die this turn; otherwise the most dangerous per hit point; paralyzed first."""
        if self.boss and self.boss.up and self.boss in foes and (self.boss in p.adv_vs):
            return self.boss
        exp = p.weapon["to_hit"] and avg(parse_dice(p.weapon["damage"][0]["dice"])) + p.weapon["damage"][0]["bonus"]
        killable = [f for f in foes if f.hp + f.temp <= exp * p.n_attacks and not f.cond.get("charmed_hp")]
        if killable:
            return max(killable, key=lambda f: f.hp)
        held = [f for f in foes if f.cond.get("paralyzed")]
        if held and p.front:
            return held[0]
        active = [f for f in foes if not f.cond.get("charmed_hp")] or foes
        return max(active, key=lambda f: self.threat(f) / max(1, f.hp + f.temp))

    def threat(self, f):
        if not f.attacks:
            return 1
        n = 2 if f.multi else 1
        return n * max(avg(a["dmg"]) for a in f.attacks) + (5 if f.specials else 0)

    def weapon_dmg(self, p):
        d = p.weapon["damage"][0]
        return parse_dice(d["dice"]), d["bonus"], d.get("gwf", False), d["type"]

    def weapon_hit(self, p, t):
        dice, bonus, gwf, kind = self.weapon_dmg(p)
        dice = (dice[0], dice[1], bonus)
        extra = 0
        if p.marked is t:
            extra += self.rng.randint(1, 6)
        if p.extra_rounds and p.extra_dmg and not getattr(p, "_rider_used", False):
            extra += p.extra_dmg
            p._rider_used = True
        dealt = self.make_attack(p, t, p.weapon["to_hit"], dice, kind, melee=p.weapon["kind"] == "melee",
                                 gwf=gwf, extra=extra)
        if dealt >= 0 and p.monk and "Stunning Strike" in p.p["features"] and t.up and not t.cond.get("stunned")                 and p.res.get("Focus Points", 0) > 0 and (self.boss is t or self.threat(t) >= 10) and getattr(p, "_stun_turn", 0) != p.turns:
            p._stun_turn = p.turns
            p.res["Focus Points"] -= 1
            self.log[("used", p.slug, "Stunning Strike")] += 1
            if not self.save(t, "con", 8 + p.p["pb"] + p.p["mods"]["wis"]):
                t.cond["stunned"] = True
        if dealt >= 0:
            if "Thunder Pulse" in p.weapon["name"]:
                t.taunt = p
            if p.paladin and t.up and (self.boss is t or t.hp > 15) and (p.res.get("Divine Smite", 0) > 0 or self.may_spend(p, 1)):
                if p.res.get("Divine Smite", 0) > 0:
                    p.res["Divine Smite"] -= 1
                    lvl = 1
                else:
                    lvl = self.spend(p, 1)
                self.damage(p, t, roll((1 + lvl, 8, 0), rng=self.rng), "radiant")
                self.log[("used", p.slug, "Divine Smite")] += 1
        return dealt

    def attack_options(self, p, foes, options):
        pc = p.p
        # weapon attack routine
        dice, bonus, gwf, _ = self.weapon_dmg(p)
        t0 = self.choose_target(p, foes)
        ev = p.n_attacks * p_hit(p.weapon["to_hit"], t0.ac, self.attack_adv(p, t0)) * (avg(dice) + 0.0 + bonus)
        options.append((ev, "weapon", lambda: [self.weapon_hit(p, self.choose_target(p, self.enemies(p)))
                                               for _ in range(p.n_attacks) if self.enemies(p)]))
        # damage spells and save effects (cantrips free, leveled spells only within the slot budget)
        for name, sa in p.saveatk.items():
            if not sa["damage"] or not sa["damage"][0]["dice"] or name not in p.spells and sa["spell_level"] is not None:
                continue
            lvl = sa["spell_level"]
            if lvl is None:
                continue
            if lvl > 0 and not self.may_spend(p, lvl):
                continue
            dmg = parse_dice(sa["damage"][0]["dice"])
            n = min(len(foes), aoe_targets(sa["aoe"]))
            per = sum(avg(dmg) * (p_fail(sa["dc"], f.saves.get(sa["save"], 0)) + (0.5 * (1 - p_fail(sa["dc"], f.saves.get(sa["save"], 0))) if sa["half"] else 0))
                      for f in sorted(foes, key=lambda f: -f.hp)[:n])
            # small foes: cap at their hit points
            per = min(per, sum(f.hp for f in sorted(foes, key=lambda f: -f.hp)[:n]) * 1.0)
            if lvl > 0 and n < 3 and not self.big_fight():
                per *= 0.5                     # not worth a slot on one or two minor foes
            options.append((per, name, lambda sa=sa, n=n: self.cast_save(p, sa, n)))
        # Magic Missile
        mm = next((a for a in pc["attacks"] if a["name"] == "Magic Missile"), None)
        if mm and "Magic Missile" in p.spells and self.may_spend(p, 1):
            d = mm["damage"][0]
            options.append((3 * (avg(parse_dice(d["dice"])) + d["bonus"]) * 0.9, "Magic Missile",
                            lambda d=d: self.magic_missile(p, d)))
        self.control_options(p, foes, options)

    def pc_action(self, p, foes):
        p._rider_used = False
        pc = p.p
        options = [(0, "wait", lambda: None)]        # (expected value, label, fn)
        if foes:
            self.attack_options(p, foes, options)
        best = max(options, key=lambda o: o[0])
        if self.lever_choice(p, best):
            return
        if best[1] not in ("weapon", "wait"):
            self.log[("used", p.slug, best[1])] += 1
        best[2]()

    def control_options(self, p, foes, options):
        pc = p.p
        if not p.conc:
            if "Hypnotic Pattern" in p.spells and len(foes) >= 3 and self.may_spend(p, 3):
                n = min(len(foes), 5)
                tg = sorted(foes, key=lambda f: -self.threat(f))[:n]
                ev = sum(p_fail(pc["spell_dc"], f.saves["wis"], 1 if f.fey else 0) * self.threat(f) * 2.5 for f in tg)
                options.append((ev, "Hypnotic Pattern", lambda tg=tg: self.cast_control(p, "Hypnotic Pattern", tg, "wis", "charmed_hp", 3)))
            if "Hold Person" in p.spells and self.may_spend(p, 2):
                hum = [f for f in foes if "humanoid" in f.st.get("type", "")]
                if hum:
                    t = max(hum, key=lambda f: self.threat(f) * min(f.hp, 60))
                    if t.hp > 25:
                        ev = p_fail(pc["spell_dc"], t.saves["wis"]) * self.threat(t) * 3 + 8
                        options.append((ev, "Hold Person", lambda t=t: self.cast_control(p, "Hold Person", [t], "wis", "paralyzed", 2)))
            if "Bless" in p.spells and self.round <= 2 and self.big_fight() and self.may_spend(p, 1):
                allies = [x for x in self.party if x.up][:3]
                ev = sum(0.125 * x.n_attacks * (avg(self.weapon_dmg(x)[0]) + self.weapon_dmg(x)[1]) * 3 for x in allies)
                options.append((ev, "Bless", lambda allies=allies: self.cast_bless(p, allies)))
            if "Faerie Fire" in p.spells and len(foes) >= 3 and self.big_fight() and self.may_spend(p, 1) and self.round <= 2:
                options.append((len(foes) * 1.5, "Faerie Fire", lambda: self.cast_control(p, "Faerie Fire", self.rng.sample(foes, min(4, len(foes))), "dex", "outlined", 1)))

    def lever_choice(self, p, best):
        # objective levers: a PC whose best option is weak goes for the lever instead
        open_levers = [lv for lv in self.levers if lv["done"] < lv.get("successes", 1) and not self.lever_spent(lv)
                       and self.round >= lv.get("from_round", 1) and lv.get("_taken") != self.round]
        # priority levers: the party's weakest attacker commits to them every turn
        lever = next((lv for lv in open_levers if lv.get("priority") and p is self.puller()), None)
        if lever is None:
            lever = next((lv for lv in open_levers if not lv.get("priority") and best[0] <= lv.get("worth", 12)), None)
        if lever:
            lever["_taken"] = self.round
            self.do_lever(p, lever)
            return True
        return False

    def puller(self):
        up = [x for x in self.party if x.up]
        return min(up, key=lambda x: x.n_attacks * (avg(parse_dice(x.weapon["damage"][0]["dice"])) + x.weapon["damage"][0]["bonus"])) if up else None

    def lever_spent(self, lv):
        """A cancel/halve lever is pointless once its waves are gone."""
        if lv.get("effect") in ("cancel_waves", "halve_waves"):
            src = lv.get("source", "moonwell")
            return src in self.cancelled or not any(not w.get("spawned") and w["from"] == src for w in self.waves)
        return False

    def do_lever(self, p, lv):
        if d20(rng=self.rng) + lv.get("bonus", 4) >= lv.get("dc", 10):
            lv["done"] += 1
            if lv["done"] >= lv.get("successes", 1):
                eff, src = lv.get("effect"), lv.get("source", "moonwell")
                self.log[("lever", lv["name"])] += 1
                self.log[("lever_round", lv["name"])] += self.round
                if eff == "cancel_waves":
                    self.cancelled.add(src)
                elif eff == "halve_waves":
                    self.halved[src] += 1
                elif eff == "end_fight":
                    self.ended = "win"
                elif eff == "damage":
                    dmg = parse_dice(lv["damage"])
                    for f in self.rng.sample(self.enemies(p), min(len(self.enemies(p)), lv.get("targets", 2))):
                        ok = self.save(f, lv.get("save", "dex"), lv.get("save_dc", 12))
                        d = roll(dmg, rng=self.rng)
                        self.damage(p, f, d // 2 if ok else d)

    def cast_save(self, p, sa, n):
        lvl = sa["spell_level"]
        if lvl:
            lvl = self.spend(p, lvl)
        foes = self.enemies(p)
        targets = sorted(foes, key=lambda f: -f.hp)[:n] if n > 1 else [self.choose_target(p, foes)]
        dmg = parse_dice(sa["damage"][0]["dice"])
        if lvl and lvl > sa["spell_level"]:
            dmg = (dmg[0] + (lvl - sa["spell_level"]), dmg[1], dmg[2])
        for t in targets:
            ok = self.save(t, sa["save"], sa["dc"])
            d = roll(dmg, rng=self.rng) + sa["damage"][0]["bonus"]
            if p.extra_rounds and p.extra_dmg and not p._rider_used:
                d += p.extra_dmg
                p._rider_used = True
            self.damage(p, t, d // 2 if ok and sa["half"] else 0 if ok else d)
            if not ok and sa["name"] == "Vicious Mockery":
                t.mock = True

    def magic_missile(self, p, d):
        self.spend(p, 1)
        for _ in range(3):
            foes = self.enemies(p)
            if foes:
                self.damage(p, self.choose_target(p, foes), roll(parse_dice(d["dice"]), rng=self.rng) + d["bonus"])

    def cast_control(self, p, spell, targets, ab, cond, lvl):
        self.spend(p, lvl)
        hit = []
        for t in targets:
            if not t.up:
                continue
            if not self.save(t, ab, p.p["spell_dc"], charm=(spell == "Hypnotic Pattern")):
                t.cond[cond] = p.p["spell_dc"] if cond == "paralyzed" else True
                hit.append(t)
        if hit:
            p.conc = (spell, hit)

    def cast_bless(self, p, allies):
        self.spend(p, 1)
        for a in allies:
            a.bless = True
        p.conc = ("Bless", allies)


# --------------------------------------------------------------------------------------------- party
def load_party(slugs=None):
    files = sorted(PCS.glob("*.json"))
    profs = [json.loads(f.read_text(encoding="utf8")) for f in files if f.stem != "overrides"]
    if slugs:
        profs = [p for p in profs if p["slug"] in slugs]
    if not profs:
        sys.exit("no PC profiles in tools/sim/pcs/: run tools/sim/pcs.py")
    return profs


def short_rest(party, ally_units):
    for p in party:
        if p.dead:
            continue
        p.downed = False
        p.hp = max(p.hp, 1)
        while p.hd > 0 and p.hp < 0.75 * p.max_hp:
            p.hd -= 1
            p.hp = min(p.max_hp, p.hp + max(1, roll(p.hd_die) + p.p["mods"]["con"]))
        for k, v in p.p["resources"].items():
            if v["recovery"] == "short":
                p.res[k] = v["max"]
        if p.p["class"] == "Bard" and p.p["level"] >= 5:
            p.res["Bardic Inspiration"] = p.p["resources"].get("Bardic Inspiration", {}).get("max", 0)


def after_fight(party, rng):
    """Out-of-combat patching up between fights with no rest: stabilised PCs wake, the paladin spends
    Lay On Hands, and a priest casts Prayer of Healing if the party is low."""
    for p in party:
        if p.dead:
            continue
        p.cond.clear()
        p.bless = False
        p.conc = None
        p.marked = None
        p.adv_vs.clear()
        p.ac = p.base_ac
        p.temp = 0
        p.insp = 0
        p.extra_rounds = 0
        if p.downed:
            p.downed = False
            p.hp = 1
    healer = next((p for p in party if p.paladin and not p.dead), None)
    if healer:
        for p in sorted(party, key=lambda x: x.hp / x.max_hp):
            if p.dead or healer.res.get("Lay On Hands", 0) <= 0:
                continue
            need = int(p.max_hp * 0.5) - p.hp
            if need > 0:
                amt = min(need, healer.res["Lay On Hands"])
                healer.res["Lay On Hands"] -= amt
                p.hp += amt
    pr = next((p for p in party if "Prayer of Healing" in p.spells and p.slots.get(2, 0) > 0 and not p.dead), None)
    if pr and sum(p.hp for p in party if not p.dead) < 0.5 * sum(p.max_hp for p in party if not p.dead):
        pr.slots[2] -= 1
        for p in party:
            if not p.dead:
                p.hp = min(p.max_hp, p.hp + roll(parse_dice("2d8"), rng=rng) + pr.p["mods"][pr.p["spellcasting"]])


# ----------------------------------------------------------------------------------------- one run
def run_session(spec, profs, rng):
    party = [PC(p) for p in profs]
    allies = []
    out = []
    fights = spec["fights"]
    spent = {}
    for i, f in enumerate(fights):
        rest = f.get("rest_before")
        if rest == "short" and rng.random() < f.get("rest_chance", 1.0):
            short_rest(party, allies)
        if rest == "long":
            party = [PC(p) for p in profs]
            spent = {}
        for a in f.get("allies", []):
            if rng.random() < a.get("chance", 1.0) and not any(x.name == a.get("name") for x in allies):
                u = Monster(a["creature"], side="ally", label=a.get("name"))
                u.front = not all(x["ranged"] for x in u.attacks)
                allies.append(u)
        rec = {"id": f["id"], "skipped": False}
        if rng.random() < f.get("skip_chance", 0.0):
            rec["skipped"] = True
            out.append(rec)
            continue
        if all(p.dead for p in party):
            break
        fights_left = next((j for j, g in enumerate(fights[i + 1:], 1) if g.get("rest_before") == "long"), len(fights) - i)
        start_hp = {p.slug: p.hp for p in party}
        start_slots = sum(sum(p.slots.values()) for p in party)
        fight = Fight(f, party, allies, {"fights_left": fights_left, "spent": spent}, rng)
        result = fight.run()
        boss = fight.boss
        rec.update({
            "result": result, "rounds": fight.round,
            "downs": fight.log["pc_down"], "deaths": fight.log["pc_dead"],
            "hp_lost": sum(start_hp[p.slug] - max(p.hp, 0) for p in party if not p.dead) / sum(p.max_hp for p in party),
            "slots_used": start_slots - sum(sum(p.slots.values()) for p in party),
            "boss_rounds": (boss.turns if boss else None), "boss_dead": (boss.dead if boss else None),
            "boss_dmg": (boss.dmg_dealt if boss else None),
            "levers": {k[1]: v for k, v in fight.log.items() if isinstance(k, tuple) and k[0] == "lever"},
            "lever_round": {k[1]: v for k, v in fight.log.items() if isinstance(k, tuple) and k[0] == "lever_round"},
            "dmg_by": {k[2]: v for k, v in fight.log.items() if isinstance(k, tuple) and k[0] == "dmg" and k[1] == "foe"},
            "used": {(k[1], k[2]): v for k, v in fight.log.items() if isinstance(k, tuple) and k[0] == "used"},
            "allies_lost": sum(1 for a in fight.allies if a.dead),
            "foes_spawned": len(fight.foes),
        })
        allies = [a for a in allies if not a.dead]
        for a in allies:
            a.cond.clear()
        out.append(rec)
        if result in ("tpk", "timeout"):
            break
        after_fight(party, rng)
    return out, party


# ---------------------------------------------------------------------------------------------- report
def pct(x):
    return f"{100 * x:.0f}%"


def fresh_wins(spec, profs, n, rng):
    """Each fight alone, full resources, no allies: separates 'this fight is hard' from 'the chain wears them down'."""
    out = {}
    for f in spec["fights"]:
        wins = 0
        for _ in range(n):
            fight = Fight(f, [PC(p) for p in profs], [], {"fights_left": 1, "spent": {}}, rng)
            wins += fight.run() == "win"
        out[f["id"]] = wins / n
    return out


def report(spec, profs, runs, n, fresh):
    fights = spec["fights"]
    lines = [f"# Simulation: {spec['name']}", "",
             f"{n} runs. Party: " + ", ".join(f"{p['name']} ({p['class']} {p['level']}, HP {p['hp_max']}, AC {p['ac']})" for p in profs) + ".",
             "Each run plays the fights in order with HP, slots and resources carried over (rests only where the spec says).", ""]
    flags = []
    complete = sum(1 for r, _ in runs if r and r[-1]["id"] == fights[-1]["id"]
                   and all(x.get("result", "win") == "win" for x in r))
    tpk = sum(1 for r, _ in runs if any(x.get("result") == "tpk" for x in r))
    any_death = sum(1 for _, party in runs if any(p.dead for p in party))
    lines += ["## Session", "",
              f"- Party finishes every fight: **{pct(complete / n)}**",
              f"- Total party kill somewhere: **{pct(tpk / n)}**",
              f"- At least one PC dies: **{pct(any_death / n)}**", ""]
    lines += ["## Fights", "",
              "Played: share of runs that reach the fight and fight it. Win/TPK/death: of those. "
              "Win (fresh): the same fight alone with a fully rested party and no allies.", "",
              "| Fight | Played | Win | Win (fresh) | TPK | PC death | Downs/fight | Rounds | Party HP lost | Slots used |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    detail = []
    for f in fights:
        recs = [x for r, _ in runs for x in r if x["id"] == f["id"]]
        played = [x for x in recs if not x["skipped"]]
        if not played:
            lines.append(f"| {f['id']} · {f.get('name', '')} | 0 | | {pct(fresh[f['id']])} | | | | | | |")
            continue
        k = len(played)
        win = sum(x["result"] == "win" for x in played) / k
        tp = sum(x["result"] == "tpk" for x in played) / k
        death = sum(x["deaths"] > 0 for x in played) / k
        downs = sum(x["downs"] for x in played) / k
        rounds = sorted(x["rounds"] for x in played)
        hp = sorted(x["hp_lost"] for x in played)
        slots = sum(x["slots_used"] for x in played) / k
        med = lambda v: v[len(v) // 2]
        p90 = lambda v: v[int(len(v) * 0.9)]
        lines.append(f"| {f['id']} · {f.get('name', '')} | {pct(k / n)} | {pct(win)} | {pct(fresh[f['id']])} | {pct(tp)} | {pct(death)} | {downs:.1f} | "
                     f"{med(rounds)} (90%: {p90(rounds)}) | {pct(med(hp))} (90%: {pct(p90(hp))}) | {slots:.1f} |")
        # flags
        label = f"{f['id']} · {f.get('name', '')}"
        if fresh[f["id"]] < 0.9:
            flags.append(f"**{label} is too hard on its own:** a fully rested party wins only {pct(fresh[f['id']])}.")
        elif tp >= 0.05:
            flags.append(f"**{label} is hard only after the fights before it:** fresh win {pct(fresh[f['id']])}, "
                         f"but TPK in {pct(tp)} of runs that reach it.")
        if death >= 0.10:
            flags.append(f"**{label} kills PCs:** a PC dies in {pct(death)} of runs.")
        if med(hp) < 0.10 and downs < 0.1:
            flags.append(f"**{label} is a walkover:** median party HP lost {pct(med(hp))}, almost no one drops.")
        if p90(hp) - hp[int(len(hp) * 0.1)] > 0.45:
            flags.append(f"**{label} is swingy:** party HP lost ranges {pct(hp[int(len(hp) * 0.1)])}–{pct(p90(hp))} (10th–90th percentile).")
        timeouts = sum(x["result"] == "timeout" for x in played) / k
        if timeouts > 0.05:
            flags.append(f"**{label} drags:** {pct(timeouts)} of runs hit {MAX_ROUNDS} rounds (endless waves?).")
        if f.get("boss"):
            br = sorted(x["boss_rounds"] or 0 for x in played)
            bd = sum(x["boss_dmg"] or 0 for x in played) / k
            early = sum((x["boss_rounds"] or 0) <= 2 and x["boss_dead"] for x in played) / k
            killed = sum(bool(x["boss_dead"]) for x in played) / k
            party_hp = sum(p["hp_max"] for p in profs)
            detail.append(f"- **{label} boss ({load_npc(f['boss'])['name']})**: killed in {pct(killed)} of fights, "
                          f"takes a median {med(br)} turns, deals {bd:.0f} damage on average ({pct(bd / party_hp)} of party max HP); "
                          f"dead within 2 of its turns in {pct(early)}.")
            if early > 0.4 or bd < 0.12 * party_hp and killed > 0.5:
                flags.append(f"**{label} boss is too easy:** dead within 2 of its turns in {pct(early)} of fights, "
                             f"deals only {bd:.0f} damage on average.")
        dmg = Counter()
        for x in played:
            dmg.update(x["dmg_by"])
        if dmg:
            tot = sum(dmg.values())
            top = ", ".join(f"{load_npc(s)['name']} {pct(v / tot)}" for s, v in dmg.most_common(3))
            detail.append(f"- **{label} damage to the party** (share): {top}.")
        lv = Counter()
        lvr = Counter()
        for x in played:
            lv.update(x["levers"])
            lvr.update(x["lever_round"])
        for name, c in lv.items():
            detail.append(f"- **{label} lever '{name}'** pulled in {pct(c / k)} of fights, around round {lvr[name] / c:.1f}.")
        if f.get("skip_chance"):
            detail.append(f"- **{label}** is skipped (talked/sneaked past) {pct(1 - k / max(1, len(recs)))} of the time it's reached.")
        al = sum(x["allies_lost"] for x in played) / k
        if al:
            detail.append(f"- **{label}** loses {al:.1f} allies per fight on average.")
    lines += [""]
    if flags:
        lines += ["## Flags", ""] + [f"- {x}" for x in flags] + [""]
    else:
        lines += ["## Flags", "", "- Nothing stands out: no fight is deadly, a walkover or wildly swingy.", ""]
    lines += ["## Details", ""] + detail + [""]
    # resource use
    used = Counter()
    for r, _ in runs:
        for x in r:
            used.update(x.get("used", {}))
    if used:
        lines += ["## What the party used (per session, average)", ""]
        by_pc = defaultdict(list)
        for (slug, what), c in used.items():
            by_pc[slug].append(f"{what} {c / n:.1f}")
        for p in profs:
            lines.append(f"- {p['name']}: " + ", ".join(sorted(by_pc.get(p['slug'], []))))
        lines.append("")
    # what was not modelled
    lines += ["## Not modelled", "",
              "- No grid or movement: everyone can reach everyone; melee foes prefer the front line; areas hit a few foes by size.",
              "- Monsters ignore downed PCs; terrain only through the spec's levers; no fae pranks or Usher miscasting.",
              ]
    for p in profs:
        miss = sorted(s for s in p["spells"] if s not in KNOWN and s not in UTILITY and p["spells"][s] > 0)
        if miss:
            lines.append(f"- {p['name']}: spells " + ", ".join(miss))
    unknown_traits = set()
    for f in fights:
        for w in f.get("waves", []):
            for s in w["foes"]:
                st = load_npc(s)
                for b in st.get("bonus_actions", []) + st.get("reactions", []):
                    unknown_traits.add(f"{st['name']}: {b['name']}")
                for a in st.get("actions", []):
                    if not a.get("attack") and a["name"].lower() != "multiattack" and not parse_special(a["name"], a.get("desc", "")):
                        unknown_traits.add(f"{st['name']}: {a['name']}")
    if unknown_traits:
        lines.append("- Monster actions: " + "; ".join(sorted(unknown_traits)))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("-n", type=int, default=1000)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out")
    ap.add_argument("--party", nargs="*", help="PC slugs (default: every profile in tools/sim/pcs)")
    a = ap.parse_args(argv)
    spec = yaml.safe_load(Path(a.spec).read_text(encoding="utf8"))
    profs = load_party(a.party or spec.get("party"))
    rng = random.Random(a.seed)
    random.seed(a.seed)
    runs = [run_session(spec, profs, rng) for _ in range(a.n)]
    text = report(spec, profs, runs, a.n, fresh_wins(spec, profs, max(200, a.n // 2), rng))
    if a.out:
        Path(a.out).write_text(text, encoding="utf8")
        print(f"wrote {a.out}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
