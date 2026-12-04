"""Error analysis: run the reviewer on typical beginner mistakes and save what it reports.

The programs below are written by hand to look like beginner code. For each one,
"human_issues" lists what a person reviewing the code would flag. These lists are a
judgement made BEFORE running the tool, not tool output. The programs are only
analysed by review_code(); nothing here ever executes them.

Run from the project folder (venv active):  python error_analysis.py
Result: eval_data/error_analysis.json
"""
import json
from pathlib import Path

from pipeline import review_code

SAMPLES = [
    {"id": "input_not_converted", "kind": "runtime bug",
     "code": 'age = input("How old are you? ")\nif age >= 18:\n    print("You can vote")\nelse:\n    print("Too young")\n',
     "human_issues": [{"line": 2, "issue": "input() returns text, so comparing it with a number raises TypeError"}]},
    {"id": "off_by_one", "kind": "runtime bug",
     "code": 'scores = [70, 85, 90]\ntotal = 0\nfor i in range(len(scores) + 1):\n    total = total + scores[i]\nprint("Average:", total / len(scores))\n',
     "human_issues": [{"line": 3, "issue": "range is one too long, so scores[i] raises IndexError"}]},
    {"id": "mutable_default", "kind": "logic bug",
     "code": 'def add_item(item, items=[]):\n    items.append(item)\n    return items\n\n\nprint(add_item("a"))\nprint(add_item("b"))\n',
     "human_issues": [{"line": 1, "issue": "mutable default argument is shared between calls"}]},
    {"id": "bare_except", "kind": "style / robustness",
     "code": 'try:\n    number = int(input("Number: "))\nexcept:\n    print("Bad input")\n',
     "human_issues": [{"line": 3, "issue": "bare except hides every kind of error"}]},
    {"id": "shadow_builtin", "kind": "style / robustness",
     "code": 'list = [3, 1, 2]\nsum = 0\nfor n in list:\n    sum = sum + n\nprint(sum)\nprint(sorted(list))\n',
     "human_issues": [{"line": 1, "issue": "name 'list' hides the built-in list"},
                      {"line": 2, "issue": "name 'sum' hides the built-in sum"}]},
    {"id": "unused_and_ignored", "kind": "mixed",
     "code": 'import os\nimport random\n\n\ndef roll():\n    result = random.randint(1, 6)\n    return 4\n',
     "human_issues": [{"line": 1, "issue": "import os is never used"},
                      {"line": 6, "issue": "result is never used"},
                      {"line": 7, "issue": "function always returns 4 instead of the roll"}]},
    {"id": "undefined_typo", "kind": "runtime bug",
     "code": 'def greet(name):\n    message = "Hello, " + name\n    print(mesage)\n\n\ngreet("Ana")\n',
     "human_issues": [{"line": 3, "issue": "'mesage' is not defined (typo for 'message')"}]},
    {"id": "division_by_zero", "kind": "runtime bug",
     "code": 'def average(numbers):\n    return sum(numbers) / len(numbers)\n\n\nprint(average([]))\n',
     "human_issues": [{"line": 2, "issue": "empty list makes len() zero, so division raises ZeroDivisionError"}]},
    {"id": "infinite_loop", "kind": "logic bug",
     "code": 'count = 0\nwhile count < 5:\n    print("Counting", count)\nprint("Done")\n',
     "human_issues": [{"line": 2, "issue": "count never changes, so the loop never ends"}]},
    {"id": "text_plus_number", "kind": "runtime bug",
     "code": 'price = 20\nprint("Total: " + price)\n',
     "human_issues": [{"line": 2, "issue": "joining text and a number with + raises TypeError"}]},
    {"id": "equals_none", "kind": "style / robustness",
     "code": 'result = None\nif result == None:\n    print("empty")\n',
     "human_issues": [{"line": 2, "issue": "compare with None using 'is None'"}]},
    {"id": "or_condition", "kind": "logic bug",
     "code": 'choice = input("Pick 1 or 2: ")\nif choice == "1" or "2":\n    print("valid")\n',
     "human_issues": [{"line": 2, "issue": "'or \"2\"' is always true, so every input is accepted"}]},
    {"id": "return_in_loop", "kind": "logic bug",
     "code": 'def find_even(numbers):\n    for n in numbers:\n        if n % 2 == 0:\n            return n\n        else:\n            return None\n',
     "human_issues": [{"line": 6, "issue": "returns None after checking only the first number"}]},
    {"id": "missing_global", "kind": "runtime bug",
     "code": 'counter = 0\n\n\ndef add():\n    counter = counter + 1\n\n\nadd()\n',
     "human_issues": [{"line": 5, "issue": "counter is local here and read before it is set (UnboundLocalError)"}]},
    {"id": "spacing_style", "kind": "style / robustness",
     "code": 'def calc(a,b):\n  x=a+b\n  return x\nprint(calc(1,2))\n',
     "human_issues": [{"line": 1, "issue": "missing space after comma"},
                      {"line": 2, "issue": "missing spaces around ="},
                      {"line": 4, "issue": "two blank lines expected before top-level code"}]},
    {"id": "syntax_python2_print", "kind": "syntax error",
     "code": 'name = "Ana"\nprint "Hello", name\n',
     "human_issues": [{"line": 2, "issue": "Python 2 print statement; Python 3 needs print(...)"}]},
    {"id": "syntax_missing_colon", "kind": "syntax error",
     "code": 'for i in range(3)\n    print(i)\n',
     "human_issues": [{"line": 1, "issue": "missing colon at the end of the for line"}]},
    {"id": "syntax_unexpected_indent", "kind": "syntax error",
     "code": 'def show():\n    print("a")\n      print("b")\n',
     "human_issues": [{"line": 3, "issue": "line is indented more than the one above it"}]},
    {"id": "syntax_assign_in_if", "kind": "syntax error",
     "code": 'x = 5\nif x = 5:\n    print("five")\n',
     "human_issues": [{"line": 2, "issue": "'=' assigns; comparing needs '=='"}]},
    {"id": "clean_control", "kind": "clean",
     "code": 'def square(n):\n    return n * n\n\n\nprint(square(4))\n',
     "human_issues": []},
]


def collect_findings(result):
    """Gather every finding-like object that the result holds in a list."""
    found = []
    for name, value in vars(result).items():
        if isinstance(value, (list, tuple)):
            for item in value:
                if hasattr(item, "rule") and hasattr(item, "line"):
                    found.append((name, item))
    return found


def describe(name, item):
    return {
        "from_field": name,
        "source": str(getattr(item, "source", "")),
        "rule": str(getattr(item, "rule", "")),
        "line": getattr(item, "line", None),
        "severity": str(getattr(item, "severity", "")),
        "message": str(getattr(item, "message", "")),
        "explanation": str(getattr(item, "explanation", "")),
        "suggestion": str(getattr(item, "suggestion", "")),
    }


def main():
    rows = []
    shown_structure = False
    for sample in SAMPLES:
        result = review_code(sample["code"])
        if not shown_structure:
            print("Fields on the result:", {k: type(v).__name__ for k, v in vars(result).items()})
            shown_structure = True
        findings = [describe(n, i) for n, i in collect_findings(result)]
        rows.append({
            "id": sample["id"],
            "kind": sample["kind"],
            "code": sample["code"],
            "human_issues": sample["human_issues"],
            "tool_findings": findings,
        })
        tool = ", ".join(f'{f["rule"]}@{f["line"]}' for f in findings) or "nothing"
        print(f'{sample["id"]}: human {len(sample["human_issues"])} | tool: {tool}')

    out = Path("eval_data") / "error_analysis.json"
    out.write_text(json.dumps({"samples": rows}, indent=2), encoding="utf-8")
    print(f"Saved {len(rows)} samples to {out.resolve()}")


if __name__ == "__main__":
    main()