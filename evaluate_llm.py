"""Generate model-written wording for 10 sample findings, to compare with the standard text.

Needs Ollama running. Writes eval_data/llm_samples.json. The sample code is only
analysed, never executed.
"""
import json
import time
from pathlib import Path

from llm_explain import DEFAULT_MODEL, OllamaProvider, enhance_explanation
from pipeline import review_code

SAMPLES = {
    "E701": 'if age > 18: print("adult")\n',
    "E712": 'if is_done == True:\n    print("finished")\n',
    "E721": 'if type(value) == type(5):\n    print("number")\n',
    "E741": "l = [1, 2, 3]\n",
    "F405": "from math import *\nprint(sqrt(16))\n",
    "F632": 'if name is "Anna":\n    print("hi")\n',
    "F811": 'def greet():\n    print("hi")\n\n\ndef greet():\n    print("hello")\n',
    "F841": "def total():\n    result = 5 + 3\n    return 8\n",
    "W191": 'def hello():\n\tprint("hi")\n',
    "W605": 'pattern = "\\d+"\n',
}
OUT = Path(__file__).parent / "eval_data" / "llm_samples.json"


def main():
    provider = OllamaProvider()
    results = []
    for rule, code in SAMPLES.items():
        findings = review_code(code).ruff_findings
        finding = next((f for f in findings if f.rule == rule), None)
        if finding is None:
            print(f"{rule}: Ruff did not report this rule, skipped")
            continue
        start = time.perf_counter()
        wording = enhance_explanation(finding, code, provider)
        seconds = time.perf_counter() - start
        results.append({
            "rule": rule,
            "code": code,
            "standard_explanation": finding.explanation,
            "standard_suggestion": finding.suggestion,
            "model_wording": wording,
            "seconds": round(seconds, 1),
        })
        print(f"{rule}: {seconds:.1f} s, {'ok' if wording else 'NO ANSWER'}")
    OUT.write_text(
        json.dumps({"model": DEFAULT_MODEL, "samples": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {len(results)} samples to {OUT}")


if __name__ == "__main__":
    main()