#!/usr/bin/env python3
"""Tuning dials: the foe counts a GM can change mid-session, and what each setting does.

For every fight in a spec, each foe group in each wave (not the boss) is a dial. Each dial is
tried at its written count and up to two either side, with the fight played alone 300 times
twice: once with the party rested, once arriving worn (half HP, half slots and resources).
The dials that swing the win rate most go into a small table per fight.

    python tools/sim/dials.py tools/sim/encounters/the-holdout.yaml            # print the tables
    python tools/sim/dials.py tools/sim/encounters/the-holdout.yaml --write    # also put them in the encounter file

--write puts each table under its node's Composition in the spec's `source` file, between
<!-- sim-dials:ID --> markers, replacing an older table. A fight finds its node by `node:` in the
spec (the heading text, e.g. "Node B") or, by default, a heading "### Node <id> ".
"""
import argparse
import copy
import random
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sim import PC, Fight, load_npc, load_party  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SPREAD = 2          # settings tried either side of the written count
KEEP = 4            # dials shown per fight (the ones that swing the win rate most)


def party(profs, worn):
    pcs = [PC(p) for p in profs]
    if worn:
        for p in pcs:
            p.hp = max(1, p.max_hp // 2)
            p.slots = {k: v // 2 for k, v in p.slots.items()}
            p.res = {k: v // 2 for k, v in p.res.items()}
    return pcs


def win_rate(fight, profs, worn, n, rng):
    return sum(Fight(fight, party(profs, worn), [], {"fights_left": 1, "spent": {}}, rng).run() == "win"
               for _ in range(n)) / n


def wave_label(w):
    if w.get("every"):
        when = f"Round {w['round']}+ (every {'round' if w['every'] == 1 else str(w['every']) + ' rounds'})"
    else:
        when = "Start" if w["round"] == 1 else f"Round {w['round']}"
    return when + (f" ({w['from']})" if w.get("from") and w["round"] > 1 else "")


def dials(fight):
    """(wave index, slug, written count) for every foe group except the boss."""
    return [(i, slug, int(n)) for i, w in enumerate(fight.get("waves", []))
            for slug, n in w["foes"].items() if slug != fight.get("boss")]


def with_count(fight, wi, slug, n):
    f = copy.deepcopy(fight)
    foes = f["waves"][wi]["foes"]
    if n:
        foes[slug] = n
    else:
        foes.pop(slug)
    return f


def fight_dials(fight, profs, n, rng):
    rows = []
    for wi, slug, now in dials(fight):
        settings = range(max(0, now - SPREAD), now + SPREAD + 1)
        res = [(k, win_rate(with_count(fight, wi, slug, k), profs, False, n, rng),
                win_rate(with_count(fight, wi, slug, k), profs, True, n, rng)) for k in settings]
        swing = max(r[2] for r in res) - min(r[2] for r in res)
        label = f"{wave_label(fight['waves'][wi])}: {load_npc(slug)['name']}"
        rows.append((swing, label, now, res))
    rows.sort(key=lambda r: -r[0])
    return [r for r in rows[:KEEP] if r[0] > 0.02]


def table(fight, rows, n):
    out = [f"<!-- sim-dials:{fight['id']} -->",
           f"**Tuning dials** (simulator, {n} fights per setting). Win % with the party **rested / worn** "
           "(arriving at half HP, slots and resources); bold is the count as written. Gaps under 5 points are noise.", "",
           "| Dial | Fewer ← count: rested / worn → More |", "|---|---|"]
    for _, label, now, res in rows:
        cells = []
        for k, rested, worn in res:
            c = f"{k}: {round(rested * 100)} / {round(worn * 100)}"
            cells.append(f"**{c}**" if k == now else c)
        out.append(f"| {label} | {' · '.join(cells)} |")
    if not rows:
        out.append("| (no foe count moves the result much) | |")
    out += ["", "Turn a dial down when the party arrives hurt or round 1 goes badly, up when they're "
            "cruising. Waves that haven't arrived are the easiest to change unseen.",
            "<!-- /sim-dials -->"]
    return "\n".join(out)


def insert(md, heading, block, fid):
    """Put block in the node section that starts with heading: replace old markers, else after the
    Composition list, else before **Exit:**, else at the end of the section."""
    m = re.search(rf"^#+ {re.escape(heading)}\b.*$", md, re.M)
    if not m:
        raise SystemExit(f"no heading '{heading}' for fight {fid}; set `node:` in the spec")
    nxt = re.search(r"^#{1,3} ", md[m.end():], re.M)
    start, end = m.end(), m.end() + (nxt.start() if nxt else len(md) - m.end())
    sec = md[start:end]
    old = re.search(rf"<!-- sim-dials:{re.escape(str(fid))} -->.*?<!-- /sim-dials -->", sec, re.S)
    if old:
        sec = sec[:old.start()] + block + sec[old.end():]
    else:
        comp = re.search(r"^\*\*Composition.*?\n\n", sec, re.M | re.S)
        at = comp.end() if comp else (sec.find("**Exit:**") if "**Exit:**" in sec else len(sec.rstrip()) + 1)
        sec = sec[:at] + block + "\n\n" + sec[at:]
    return md[:start] + sec + md[end:]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("-n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--write", action="store_true", help="put the tables in the spec's source encounter file")
    ap.add_argument("--out", help="also save all the tables to this file")
    ap.add_argument("--party", nargs="*")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")       # the tables use arrows; Windows consoles default to cp1252
    spec = yaml.safe_load(Path(a.spec).read_text(encoding="utf8"))
    profs = load_party(a.party or spec.get("party"))
    rng = random.Random(a.seed)
    random.seed(a.seed)
    blocks, text = {}, ""
    for f in spec["fights"]:
        blocks[f["id"]] = table(f, fight_dials(f, profs, a.n, rng), a.n)
        part = f"## {f['id']} · {f.get('name', '')}\n\n{blocks[f['id']]}\n\n"
        print(part, flush=True)
        text += part
    if a.out:
        Path(a.out).write_text(f"# Tuning dials: {spec['name']}\n\n" + text, encoding="utf8")
    if a.write:
        path = ROOT / spec["source"]
        md = path.read_text(encoding="utf8")
        for f in spec["fights"]:
            md = insert(md, f.get("node") or f"Node {f['id']}", blocks[f["id"]], f["id"])
        path.write_text(md, encoding="utf8")
        print(f"wrote dials into {spec['source']}")


if __name__ == "__main__":
    main()
