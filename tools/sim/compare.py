#!/usr/bin/env python3
"""Try fixes side by side: run a spec and named variants of it, and print one comparison table.

    python tools/sim/compare.py tools/sim/encounters/the-holdout.yaml VARIANTS.yaml [-n 1000] [--out FILE]

VARIANTS.yaml is a list of named variants, each a list of edits applied to a copy of the spec:

    - name: 2 fewer opening Hunters
      edits:
        - {fight: "*", wave: start, foe: moon-elf-hunter, add: -2}
    - name: Sure rest before the Tower
      edits:
        - {fight: E, set: {rest_chance: 1.0}}
    - name: Both
      edits: [...]

An edit picks fights (`fight`: an id, a list of ids, or "*"). With `foe`, it changes that foe's count
in the chosen waves (`wave`: start, reinforcements, all, or a round number) by `add` or to `to`
(never below 0; a fight without that foe is left alone). With `set`, it sets keys on the fight
itself (rest_chance, skip_chance, a lever list...).
"""
import argparse
import copy
import random
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sim import fresh_wins, load_party, run_session  # noqa: E402


def apply(spec, edits):
    spec = copy.deepcopy(spec)
    for e in edits:
        ids = e.get("fight", "*")
        ids = None if ids == "*" else {str(i) for i in (ids if isinstance(ids, list) else [ids])}
        for f in spec["fights"]:
            if ids is not None and str(f["id"]) not in ids:
                continue
            f.update(copy.deepcopy(e.get("set", {})))
            if "foe" not in e:
                continue
            which = e.get("wave", "all")
            for w in f.get("waves", []):
                if not (which == "all" or which == "start" and w["round"] == 1
                        or which == "reinforcements" and w["round"] > 1 or which == w["round"]):
                    continue
                if e["foe"] not in w["foes"]:
                    continue
                n = e["to"] if "to" in e else w["foes"][e["foe"]] + e.get("add", 0)
                if n > 0:
                    w["foes"][e["foe"]] = n
                else:
                    w["foes"].pop(e["foe"])
    return spec


def measure(spec, profs, n, seed):
    rng = random.Random(seed)
    random.seed(seed)
    runs = [run_session(spec, profs, rng) for _ in range(n)]
    last = spec["fights"][-1]["id"]
    out = {"clear": sum(1 for r, _ in runs if r and r[-1]["id"] == last and all(x.get("result", "win") == "win" for x in r)) / n,
           "tpk": sum(1 for r, _ in runs if any(x.get("result") == "tpk" for x in r)) / n,
           "fresh": fresh_wins(spec, profs, max(200, n // 2), rng)}
    for f in spec["fights"]:
        played = [x for r, _ in runs for x in r if x["id"] == f["id"] and not x["skipped"]]
        out[f["id"]] = sum(x["result"] == "win" for x in played) / len(played) if played else None
    return out


def table(spec, rows):
    pc = lambda x: "–" if x is None else f"{round(x * 100)}%"
    ids = [f["id"] for f in spec["fights"]]
    out = ["| Variant | Full clear | TPK | " + " | ".join(f"{i} win (fresh)" for i in ids) + " |",
           "|---|---|---|" + "---|" * len(ids)]
    for name, m in rows:
        out.append(f"| {name} | {pc(m['clear'])} | {pc(m['tpk'])} | "
                   + " | ".join(f"{pc(m[i])} ({pc(m['fresh'][i])})" for i in ids) + " |")
    return "\n".join(out) + "\n\nWin: of the runs that play the fight, in the session. Fresh: the fight alone, party rested.\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("variants")
    ap.add_argument("-n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    ap.add_argument("--party", nargs="*")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    spec = yaml.safe_load(Path(a.spec).read_text(encoding="utf8"))
    variants = yaml.safe_load(Path(a.variants).read_text(encoding="utf8"))
    profs = load_party(a.party or spec.get("party"))
    rows = [("As written", measure(spec, profs, a.n, a.seed))]
    for v in variants:
        rows.append((v["name"], measure(apply(spec, v.get("edits", [])), profs, a.n, a.seed)))
        print(f"done: {v['name']}", file=sys.stderr)
    text = f"# Variants: {spec['name']}\n\n{a.n} sessions each, same seed.\n\n" + table(spec, rows)
    if a.out:
        Path(a.out).write_text(text, encoding="utf8")
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
