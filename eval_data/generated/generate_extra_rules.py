#!/usr/bin/env python3
"""Add labelled evaluation files for the three rules added in Sprint 4: B006, A001, SIM222.

Same method as generate_dataset.py: every case is a clean beginner program (a "base") with
one documented edit. The expected rule and line come from the edit, not from Ruff's output.
Ruff is run afterwards only to catch design mistakes (see verify()).

Run from the project folder:
    python eval_data\\generated\\generate_extra_rules.py eval_data\\generated_extra
(Keep this file next to generate_dataset.py. It never touches the 405 existing files.)
The generated programs are only analysed, never run.
"""
import json
import random
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_dataset as g  # noqa: E402  (reuses the 26 base programs and helpers)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("eval_data") / "generated_extra"
SEED = 2027
PER_RULE = 13
RULES = ["B006", "A001", "SIM222"]
SELECT = "E,F,W,B006,A001,SIM222"  # the same rule set the app uses
MARK = re.compile(r"^\u27e6([A-Z]+\d{3})\u27e7")

FUNCS = ["add_item", "save_value", "remember_word", "log_score", "collect_name",
         "store_entry", "keep_item", "record_value", "push_item", "track_result"]
BUILTINS = ["list", "dict", "set", "max", "min", "sum", "str", "input", "type", "id",
            "sorted", "filter", "map", "next", "dir", "format", "hash", "iter", "vars", "zip"]

M = "\u27e6{}\u27e7"
TEMPLATES = {
    "B006": [
        [M.format("B006") + "def <<f>>(item, items=[]):", "    items.append(item)", "    return items"],
        [M.format("B006") + "def <<f>>(key, value, store={}):", "    store[key] = value", "    return store"],
        [M.format("B006") + "def <<f>>(word, seen=set()):", "    seen.add(word)", "    return seen"],
        [M.format("B006") + "def <<f>>(score, history=[]):", "    history.append(score)", "    return len(history)"],
        [M.format("B006") + "def <<f>>(name, *, bucket=[]):", "    bucket.append(name)", "    return len(bucket)"],
    ],
    "A001": [
        [M.format("A001") + "<<b>> = 10", "print(<<b>> + 1)"],
        [M.format("A001") + '<<b>> = "text"', "print(<<b>>.upper())"],
        [M.format("A001") + "for <<b>> in range(3):", "    print(<<b>>)"],
        [M.format("A001") + "<<b>> = [3, 1, 2]", "print(<<b>>)"],
        [M.format("A001") + '<<b>> = "a,b,c".split(",")', "print(<<b>>)"],
    ],
    "SIM222": [
        ['<<n1>> = "1"', M.format("SIM222") + 'if <<n1>> == "1" or "2":', '    print("valid")'],
        ['<<n1>> = "y"', M.format("SIM222") + 'if <<n1>> == "yes" or "y":', '    print("agreed")'],
        ["<<n1>> = 1", M.format("SIM222") + "if <<n1>> == 1 or 2:", '    print("one or two")'],
        ['<<n1>> = "q"', M.format("SIM222") + 'while <<n1>> == "go" or "continue":', "    break"],
        ['<<n1>> = "red"', M.format("SIM222") + 'if <<n1>> == "red" or "green" or "blue":', '    print("colour ok")'],
    ],
}
LOCS = {"B006": ["module"], "A001": ["main", "func"], "SIM222": ["main", "func"]}

# Correct code that resembles each mistake (expected: no findings).
NEAR_MISS = [
    'def add_item(item, items=None):\n    if items is None:\n        items = []\n    items.append(item)\n    return items\n\n\nprint(add_item("a"))\n',
    'def area(width, height=1, unit=("cm", "cm")):\n    return width * height, unit\n\n\nprint(area(3))\n',
    'def mark(flag=False, label=""):\n    return label if flag else "none"\n\n\nprint(mark(True, "x"))\n',
    'numbers = list(range(3))\nprint(sum(numbers), max(numbers))\n',
    'names = ["a"]\nfirst = names[0]\nmax_value = max(1, 2)\nprint(first, max_value)\n',
    'class Box:\n    def __init__(self):\n        self.list = []\n\n    def add(self, item):\n        self.list.append(item)\n\n\nbox = Box()\nbox.add(1)\nprint(box.list)\n',
    'choice = "1"\nif choice == "1" or choice == "2":\n    print("valid")\n',
    'choice = "2"\nif choice in ("1", "2"):\n    print("valid")\n',
    'user = ""\nname = user or "anonymous"\nprint(name)\n',
]

CASES = []


def build_case(rule, j, idx, order, state):
    for attempt in range(8):
        base_name = order[state["k"] % len(order)]
        state["k"] += 1
        p = g.clone(g.BASES[base_name])
        sub = random.Random(SEED * 1000 + idx * 17 + attempt)
        cur = g.compose(p)[0]
        lines = TEMPLATES[rule][j % len(TEMPLATES[rule])]
        loc = LOCS[rule][(j + attempt) % len(LOCS[rule])]
        try:
            names = {}
            joined = "\n".join(lines)
            if "<<n1>>" in joined:
                names["n1"] = g.pick_names(sub, cur, g.VARS, 1)[0]
            if "<<b>>" in joined:
                names["b"] = g.pick_names(sub, cur, BUILTINS, 1)[0]
            if "<<f>>" in joined:
                names["f"] = g.pick_names(sub, cur, FUNCS, 1)[0]
        except RuntimeError:
            continue
        ind = "" if loc in ("main", "module") else "    "
        out, exp = [], []
        for i, line in enumerate(lines):
            m = MARK.match(line)
            if m:
                exp.append((m.group(1), i))
                line = line[m.end():]
            for key, val in names.items():
                line = line.replace(f"<<{key}>>", val)
            out.append(ind + line)
        s = g.S("\n".join(out))
        if loc == "module":
            p["between"].append(s)
        else:
            g.insert(p, loc, s, sub)
        text, pos = g.compose(p)
        try:
            compile(text, "<x>", "exec")
        except SyntaxError:
            continue
        if any(c > 5 for _, c in g.functions_cc(text)):
            continue
        expected = sorted((r, pos[s.id] + off) for r, off in exp)
        CASES.append({"file": f"single_{rule.lower()}_{j + 1:02d}.py", "group": "single",
                      "design": f"base={base_name}; rules={rule}; where={loc}",
                      "text": text, "expected": expected})
        return
    raise RuntimeError(f"could not build {rule} {j + 1}")


def ruff_findings(text):
    r = subprocess.run(["ruff", "check", "--isolated", "--no-cache", "--select", SELECT,
                        "--output-format", "json", "--stdin-filename", "x.py", "-"],
                       input=text.encode("utf-8"), capture_output=True)
    return sorted((d["code"], d["location"]["row"]) for d in json.loads(r.stdout or b"[]"))


def verify():
    problems = []
    for c in CASES:
        got = ruff_findings(c["text"])
        if got != c["expected"]:
            problems.append((c["file"], "expected", c["expected"], "ruff said", got))
    return problems


def main():
    rng = random.Random(SEED)
    order = g.BASE_NAMES[:]
    rng.shuffle(order)
    state = {"k": 0}
    idx = 0
    for rule in RULES:
        for j in range(PER_RULE):
            idx += 1
            build_case(rule, j, idx, order, state)
    for i, text in enumerate(NEAR_MISS):
        CASES.append({"file": f"nearmiss_extra_{i + 1:02d}.py", "group": "near_miss",
                      "design": "correct code that resembles a common mistake",
                      "text": text, "expected": []})
    problems = verify()
    OUT.mkdir(parents=True, exist_ok=True)
    for c in CASES:
        (OUT / c["file"]).write_bytes(c["text"].encode("utf-8"))
    labels = {
        "label_method": "Generated by generate_extra_rules.py. Expected findings come from the edit that "
                        "creates each case; Ruff was run afterwards only to catch design mistakes. "
                        "These rules (B006, A001, SIM222) were chosen after seeing which beginner "
                        "mistakes the E, F and W rules missed, so they test that the new rules work, "
                        "not how well they were chosen.",
        "cases": [{"file": c["file"], "labelled": True, "group": c["group"], "design": c["design"],
                   "expected": [{"rule": r, "line": ln} for r, ln in c["expected"]],
                   "flagged_functions": [], "syntax_error": False} for c in CASES]}
    (OUT / "labels_generated_extra.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    card = ["# Extra rules evaluation set: dataset card", "",
            f"{len(CASES)} files. Built by `generate_extra_rules.py` (seed {SEED}), reusing the 26 base programs of `generate_dataset.py`.", "",
            f"- {PER_RULE} flawed files for each of B006, A001 and SIM222, and {len(NEAR_MISS)} near-miss files that look similar but are correct.",
            "- Labels come from the edit applied to each base, not from Ruff output. Ruff was run afterwards only to catch design mistakes. "
            f"Disagreements found: {len(problems)}.",
            "- The rules were chosen after seeing which mistakes the E, F and W rules missed on 20 hand-written programs, "
            "so this set shows the new rules work as intended; it does not show they were the right choice.",
            "- Known limits: short programs; each flawed file has one finding; B006 only as a module-level function; "
            "other uses of these rules (methods, lambdas, nested functions) are not covered."]
    (OUT / "DATASET_CARD_extra.md").write_text("\n".join(card) + "\n", encoding="utf-8")
    print(len(CASES), "cases;", len(problems), "design problems")
    for p in problems[:40]:
        print(p)


if __name__ == "__main__":
    main()
