#!/usr/bin/env python3
"""Turn the Roll20 PC sheet dumps (tools/roll20/pcs/*.json, written by export_pcs.js) into the
simulator's combat profiles (tools/sim/pcs/<slug>.json). Run from the repo root:
    python tools/sim/pcs.py

The 5.5 sheet keeps a character as a pile of "integrants" (ability modifiers, attacks, damage,
spell slots...) and computes the numbers in the browser. This file recomputes the ones the
simulator needs. Where it can't (a sheet quirk), put the sheet's number in pcs/overrides.json;
it is applied last and every override is printed, so it stays visible.
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "tools" / "roll20" / "pcs"
OUT = Path(__file__).resolve().parent / "pcs"
ABILS = ["Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"]
AB3 = {a: a[:3].lower() for a in ABILS}


def load(path):
    d = json.loads(path.read_text(encoding="utf8"))
    return d["name"], d["store"]


def jl(x, default):
    """Integrant fields are sometimes JSON strings, sometimes already parsed."""
    if isinstance(x, str):
        try:
            return json.loads(x)
        except ValueError:
            return default
    return x if x is not None else default


class Sheet:
    def __init__(self, store):
        self.store = store
        self.I = store["integrants"]["integrants"]
        self.by_type = {}
        # "modifier" integrants patch other integrants (e.g. Focus Points 2 -> 4 at level 4)
        for m in self.I.values():
            if m["type"] != "modifier" or str(m.get("_enabled", True)) == "False":
                continue
            for tid, rel in jl(m.get("relations"), {}).items():
                t = self.I.get(tid)
                if rel != "modifies" or t is None:
                    continue
                for path, val in jl(m.get("modifications"), {}).items():
                    *head, last = path.split(".")
                    node = t
                    for h in head:
                        node[h] = node.get(h) if isinstance(node.get(h), dict) else jl(node.get(h), {})
                        node = node[h]
                    if last not in node or not isinstance(val, (int, float)) or val > (node.get(last) or 0):
                        node[last] = val
                for k, val in jl(m.get("concat"), {}).items():
                    if isinstance(val, (int, float)):
                        t[k] = int(t.get(k, 0) or 0) + val
        for v in self.I.values():
            self.by_type.setdefault(v["type"], []).append(v)

    # -- is this integrant switched on? ------------------------------------------------
    def target_on(self, tid, how):
        t = self.I.get(tid)
        if t is None:              # condition keys like 'restrained': off unless applied
            return False
        if "Equip" in how:
            return bool((t.get("equipData") or {}).get("equipped"))
        return str(t.get("_active")) == "True" or t.get("_active") is True

    def active(self, v, depth=0):
        if str(v.get("_enabled", True)) == "False":
            return False
        for tid, how in jl(v.get("cascades"), {}).items():
            if not self.target_on(tid, str(how)):
                return False
        p = self.I.get(v.get("parentID"))
        if p is None or depth > 8:
            return True
        if p["type"] in ("Effect", "Condition") and not self.target_on(p["_id"], "Activate"):
            return False
        if p["type"] == "Item" and (p.get("equipData") or {}).get("equippable") \
                and not (p.get("equipData") or {}).get("equipped") and v["type"] in ("Armor Class",):
            return False
        return self.active(p, depth + 1)

    def on(self, t):
        return [v for v in self.by_type.get(t, []) if self.active(v)]


def build(name, store, mod_override=None):
    s = Sheet(store)
    cls = max((v for v in s.by_type["Class Level"] if v.get("name")), key=lambda v: int(v["level"]))
    level = int(cls["level"])
    pb = 2 + (level - 1) // 4
    feats = sorted({v["name"].strip() for v in s.on("Features")})

    # ability scores: highest Set Base, plus every active Modify, unless a Set Value wins
    score = {}
    for a in ABILS:
        rows = [v for v in s.on("Ability Score") if v.get("ability") == a]
        base = max([jl(v["valueFormula"], {}).get("flatValue", 0) for v in rows if v.get("calculation") == "Set Base"] or [10])
        mod = sum(jl(v["valueFormula"], {}).get("flatValue", 0) for v in rows if v.get("calculation") == "Modify")
        setv = [jl(v["valueFormula"], {}).get("flatValue", 0) for v in rows if v.get("calculation") == "Set Value"]
        score[a] = max(setv) if setv else base + mod
    mods = {a: (score[a] - 10) // 2 for a in ABILS}
    for k, v in (mod_override or {}).items():   # overrides.json "mods": the sheet's own modifier, when it disagrees
        mods[next(a for a in ABILS if AB3[a] == k)] = v

    def ev(f, ability=None):
        """Evaluate one of the sheet's valueFormula objects."""
        f = jl(f, {})
        if isinstance(f, (int, float)):
            return f
        if isinstance(f, str):
            f = {"customFormula": f}
        total = float(f.get("flatValue", 0) or 0)
        if (f.get("ability") or {}).get("add"):
            ab = f["ability"]; total += mods[ab.get("name") or ab.get("ability")]
        if (f.get("proficiency") or {}).get("add"):
            total += pb
        if (f.get("level") or {}).get("add"):
            total += level * f["level"].get("multiplier", 1)
        if (f.get("classLevel") or {}).get("add"):
            total += level * f["classLevel"].get("multiplier", 1)
        if f.get("customFormula"):
            expr = f["customFormula"]
            for a in ABILS:
                expr = expr.replace("@{%s_mod}" % a.lower(), str(mods[a]))
            expr = expr.replace("@{pb}", str(pb)).replace("@{level}", str(level))
            if re.fullmatch(r"[\d\s+\-*/(),.maxin]*", expr):
                total += eval(expr, {"__builtins__": {}}, {"max": max, "min": min})
        if f.get("round") == "Down":
            total = math.floor(total)
        return int(total)

    con = mods["Constitution"]
    hp_max = sum(ev(v["valueFormula"]) for v in s.on("Hit Points") if v.get("hitpointType") == "Maximum")

    # AC: a Set Value (Unarmored Defense style) beats armor; armor adds DEX by its category
    acs = s.on("Armor Class")
    setv = [ev(v["valueFormula"]) for v in acs if v.get("calculation") == "Set Value"]
    bases = [v for v in acs if v.get("calculation") == "Set Base"]
    if setv:
        ac = max(setv)
    elif bases:
        b = max(bases, key=lambda v: ev(v["valueFormula"]))
        item = s.I.get(b.get("parentID")) or {}
        cat = (item.get("armorData") or {}).get("category")
        dex = mods["Dexterity"]
        ac = ev(b["valueFormula"]) + (dex if cat == "Light" else min(dex, 2) if cat == "Medium" else 0)
    else:
        ac = 10 + mods["Dexterity"]
    ac += sum(ev(v["valueFormula"]) for v in acs if v.get("calculation") == "Modify")

    speed = max([ev(v["valueFormula"]) for v in s.on("Speed") if v.get("calculation") == "Set Base" and v.get("speed") == "Walk"] or [30])
    speed += sum(ev(v["valueFormula"]) for v in s.on("Speed") if v.get("calculation") == "Modify" and v.get("speed") == "Walk")

    prof_names = " | ".join(v.get("name", "") for v in s.on("Proficiency"))
    saves = {AB3[a]: mods[a] + (pb if f"{a} Save" in prof_names else 0) for a in ABILS}

    casting = s.on("Spellcasting")
    cast_ab = casting[0]["ability"] if casting else None
    spell_dc = 8 + pb + mods[cast_ab] if cast_ab else None

    def dmg_of(d, atk_ability):
        n, size, bonus = d.get("_diceCount"), d.get("diceSize"), d.get("_bonus", 0)
        bonus = pb if bonus == "@{pb}" else int(bonus or 0)
        ab = d.get("ability")
        if ab == "auto":
            bonus += mods[atk_ability] if atk_ability else 0
        elif ab in mods:
            bonus += mods[ab]
        dice = f"{n}{size}" if n and size else ""
        return {"dice": dice, "bonus": bonus, "type": (d.get("damageType") or "").lower(),
                "gwf": "kh1" in (d.get("customDice") or "")}

    spells = {}
    for v in s.by_type.get("Spell", []):
        if str(v.get("_prepared")) == "True" or str(v.get("alwaysPrepared")) == "True":
            spells[v["name"]] = int(v.get("level", 0))

    def spell_level(v):
        p = s.I.get(v.get("parentID")) or {}
        return int(p["level"]) if p.get("type") == "Spell" else None

    def scale(dice, lvl):  # cantrip dice step up at 5, 11, 17
        if lvl != 0 or not dice:
            return dice
        n, size = dice.split("d")
        return f"{int(n) * (1 + (level >= 5) + (level >= 11) + (level >= 17))}d{size}"

    attacks, saves_atk = [], []
    deflect = None
    seen = set()
    for v in s.on("Attack"):
        a = jl(v.get("attack"), {})
        kids = [s.I[c] for c in jl(v.get("childIDs"), []) if c in s.I]
        dmg = [dmg_of(d, a.get("abilityBonus") or cast_ab) for d in kids if d["type"] == "Damage" and s.active(d)]
        lvl = spell_level(v)
        if lvl is not None and v["name"] not in spells and s.I[v["parentID"]]["name"] not in spells:
            continue                                            # spell not prepared
        for d in dmg:
            d["dice"] = scale(d["dice"], lvl)
        typ = a.get("type")
        if any(d["type"] == "reduce damage" for d in dmg):     # Deflect Attacks: a reaction, not an attack
            deflect = dmg[0]
            continue
        if typ in ("Melee", "Ranged") and not a.get("abilityBonus"):   # weapon with no ability set: STR melee, DEX ranged
            a["abilityBonus"] = "Strength" if typ == "Melee" else "Dexterity"
            dmg = [dmg_of(d, a["abilityBonus"]) for d in kids if d["type"] == "Damage" and s.active(d)]
        key = (v["name"], typ)
        if key in seen:
            continue
        seen.add(key)
        if typ in ("Melee", "Ranged") and dmg:
            ab = a.get("abilityBonus") or cast_ab
            attacks.append({"name": v["name"], "kind": typ.lower(), "to_hit": mods[ab] + pb + int(a.get("bonus", 0) or 0),
                            "damage": dmg, "range": v.get("range") or "5 ft.", "spell_level": lvl,
                            "on_hit": v.get("onHitDisplay", "")})
        elif typ == "Spell Attack" and not v.get("autoHit") and dmg:
            attacks.append({"name": v["name"], "kind": "spell", "to_hit": mods[cast_ab] + pb, "damage": dmg,
                            "range": v.get("range") or "", "spell_level": lvl, "on_hit": ""})
        elif typ in ("Spell Save", "Attack Save"):
            sv = jl(v.get("save"), {})
            dc = sv.get("saveFlat") or (ev(sv["saveFormula"]) if sv.get("saveFormula") else spell_dc)                 or 8 + pb + mods["Wisdom"]   # shortcut: no spellcasting = monk focus DC (WIS); fix if a non-monk lands here
            saves_atk.append({"name": v["name"], "dc": int(dc), "save": AB3.get(sv.get("saveAbility"), "dex"),
                              "damage": dmg, "half": "half" in (sv.get("onSucceed") or "").lower(),
                              "on_fail": sv.get("onFail", ""), "aoe": jl(v.get("aoe"), {}), "spell_level": lvl})
        elif v.get("autoHit") and dmg and typ != "Spell Attack":
            attacks.append({"name": v["name"], "kind": "auto", "to_hit": None, "damage": dmg,
                            "repeat": int(v.get("repeat", 1) or 1), "range": v.get("range") or "", "spell_level": lvl,
                            "aoe": jl(v.get("aoe"), {}), "on_hit": ""})

    heals = []
    for v in s.on("Healing"):
        lvl = spell_level(s.I.get(v.get("parentID")) or {}) if v.get("parentID") in s.I else None
        n, size = v.get("_diceCount"), v.get("diceSize")
        bonus = int(v.get("_bonus", 0) or 0) + (mods[cast_ab] if v.get("ability") == "auto" and cast_ab else 0)
        heals.append({"name": v["name"], "dice": f"{n}{size}" if n and size else "", "bonus": bonus,
                      "temp": str(v.get("isTemp")) == "True"})

    slots = {}
    for v in s.on("Spell Slot"):
        slots[v["spellLevel"]] = slots.get(v["spellLevel"], 0) + ev(v["valueFormula"])

    resources = {}
    for v in s.on("Resource"):
        rec = jl(v.get("recoveryRate"), {})
        resources[v["name"]] = {"max": ev(v.get("maxValueFormula") or {}), "current": int(v.get("value", 0) or 0),
                                "recovery": "short" if "Short Rest" in rec else "long"}

    resist = sorted({(v.get("damage") or "").lower() for v in s.on("Defense") if v.get("defense") == "Resistance"})
    hd = s.on("Hit Dice")
    sub = [v["name"] for v in s.by_type.get("Subclass", [])]
    species = [v["name"] for v in s.by_type.get("Species", [])]
    init = mods["Dexterity"] + (pb if "Alert" in feats else 0)

    return {
        "name": name, "class": cls["name"], "subclass": sub[0] if sub else "", "species": species[0] if species else "",
        "level": level, "pb": pb,
        "abilities": {AB3[a]: score[a] for a in ABILS}, "mods": {AB3[a]: mods[a] for a in ABILS},
        "saves": saves, "hp_max": hp_max, "hp_current": store.get("hitpoints", {}).get("currentHP"),
        "ac": ac, "speed": speed, "initiative": init,
        "hit_die": f"d{hd[0]['dieSize']}" if hd else "d8", "hit_dice": len(hd),
        "spell_dc": spell_dc, "spellcasting": AB3.get(cast_ab),
        "slots": {k: slots[k] for k in sorted(slots)},
        "spells": spells, "attacks": attacks, "save_attacks": saves_atk, "heals": heals,
        "deflect": deflect and {"dice": deflect["dice"], "bonus": deflect["bonus"]},
        "resources": resources, "resistances": [r for r in resist if r], "features": feats,
    }


def merge(d, o):
    for k, v in o.items():
        if isinstance(v, dict) and isinstance(d.get(k), dict):
            merge(d[k], v)
        else:
            d[k] = v


def main(argv):
    OUT.mkdir(exist_ok=True)
    ov_path = OUT / "overrides.json"
    overrides = json.loads(ov_path.read_text(encoding="utf8")) if ov_path.exists() else {}
    files = sorted(RAW.glob("*.json"))
    if not files:
        sys.exit(f"no sheet dumps in {RAW}: run export_pcs.js first (see tools/sim/README.md)")
    for f in files:
        slug = f.stem
        ov = overrides.get(slug, {})
        prof = build(*load(f), ov.get("mods"))
        prof["slug"] = slug
        for k, v in ov.items():
            if k.startswith("_"):
                continue
            print(f"  {slug}: override {k} = {json.dumps(v)}")
            if k == "attack_dice":           # {"attack name": "1d8"}: the first damage entry's dice
                for a in prof["attacks"]:
                    if a["name"] in v:
                        a["damage"][0]["dice"] = v[a["name"]]
                continue
            if k == "mods":
                continue                     # already used by build()
            if isinstance(v, dict) and isinstance(prof.get(k), dict):
                merge(prof[k], v)
            else:
                prof[k] = v
        (OUT / f"{slug}.json").write_text(json.dumps(prof, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        best = max(prof["attacks"], key=lambda a: a["to_hit"] or 0, default=None)
        print(f"{prof['name']}: {prof['class']} {prof['level']} | HP {prof['hp_max']} AC {prof['ac']} "
              f"init {prof['initiative']:+d} | mods {prof['mods']} | DC {prof['spell_dc']} slots {prof['slots']} | "
              f"best attack {best and best['name']} {best and best['to_hit']:+d}")


if __name__ == "__main__":
    main(sys.argv[1:])
