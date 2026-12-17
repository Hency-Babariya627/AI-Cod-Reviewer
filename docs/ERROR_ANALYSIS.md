# Error Analysis and Limitations

Hency Babariya (48178223) · Data Science Capstone · Draft of 17 December 2026 (Sprint 4)

## Why this document exists

The labelled evaluation (500 files) scores 100%, but its labels come from how the test files were built, so it shows that the integration works, not how the app does on typical beginner mistakes. This analysis asks a different question: **what would a human reviewer flag in beginner-style code, and how much of it does the app report, miss or explain badly?**

## Method

- 20 short programs written to look like beginner code: 16 with a mistake, 4 of them syntax errors, plus 1 clean control (`error_analysis.py`).
- For each program, the issues a human reviewer would flag were written down **before** running the app (24 issues in total). These judgements are mine, not tool output.
- `review_code()` was then run on each program and everything it reported was saved to `eval_data/error_analysis.json`.
- The programs and the issue lists were written with AI assistance (Claude). They were designed to cover common beginner mistakes, not sampled from real student work.

## Results of the first run (rule groups E, F and W)

24 issues were flagged by the human judgement. The app reported 10 of them and missed 14. It reported 12 findings in total.

| Kind of issue | Issues | Reported | Missed |
|---|---|---|---|
| Syntax errors | 4 | 4 | 0 |
| Runtime bugs (crash when run) | 6 | 2 | 4 |
| Logic bugs (wrong result, no crash) | 4 | 0 | 4 |
| Style and robustness | 7 | 2 | 5 |
| Mixed program (unused import, unused variable, wrong return) | 3 | 2 | 1 |
| **All** | **24** | **10** | **14** |

Without the syntax errors, the app reported 6 of 20 issues. Of the 11 issues that make a program crash or give a wrong answer (runtime bugs, logic bugs and the always-returns-4 bug), it reported 2: the undefined name and the variable used before assignment.

The clean program got no findings.

| Program | Human issues | What the app reported | Outcome |
|---|---|---|---|
| input_not_converted | text from `input()` compared with a number | nothing | Missed |
| off_by_one | `range(len(x) + 1)` causes IndexError | nothing | Missed |
| mutable_default | `items=[]` shared between calls | nothing | Missed |
| bare_except | bare `except:` | E722 | Reported |
| shadow_builtin | names `list` and `sum` hide built-ins (2) | nothing | Missed |
| unused_and_ignored | unused import, unused variable, always returns 4 (3) | F401, F841 | 2 of 3 reported; wrong return missed |
| undefined_typo | `mesage` not defined | F821, plus F841 on `message` | Reported |
| division_by_zero | empty list divides by zero | nothing | Missed |
| infinite_loop | `count` never changes | nothing | Missed |
| text_plus_number | `"Total: " + 20` | nothing | Missed |
| equals_none | `== None` | E711 | Reported |
| or_condition | `== "1" or "2"` always true | nothing | Missed |
| return_in_loop | returns after the first item | nothing | Missed |
| missing_global | local variable read before assignment | F823, plus F841 | Reported, but see below |
| spacing_style | missing spaces, blank lines (3) | nothing | Missed |
| 4 syntax programs | one error each | one error each, correct line | Reported |
| clean_control | none | nothing | Correct |

## What the results show

1. **The app is strong on what a linter sees: syntax errors, undefined names, unused code, a few style rules.** All four syntax errors were reported on the right line, with an explanation that matches the mistake.
2. **The app misses most mistakes that need an understanding of what the program does.** Wrong types (`input()` or `+` with a number), off-by-one ranges, division by zero, loops that never end, always-true conditions and early returns are not found by Ruff's E, F and W rules. This is a limit of the tool choice, not a bug in the code.
3. **Some style problems are missed because of the rule selection.** Shadowed built-ins, mutable default arguments and the spacing issues in `spacing_style` were not reported. Mutable default arguments and shadowed built-ins are covered by Ruff rules that were not selected (B006 and A001), and the spacing issues only by preview rules. See the section on added rules below.
4. **One reported finding has no real explanation.** The undefined-local error F823 (a crash when the program runs) fell back to the generic text, "Ruff flagged this line under this rule." It is one of the more useful findings and the beginner gets no help from it. This was fixed after the analysis (see the next section).
5. **Two findings are true but misleading.** In `undefined_typo`, F841 says `message` is never used, which is a side effect of the typo. In `missing_global`, F841 says `counter` is never used and suggests deleting the line, while the real problem is a missing `global` or a different design. A beginner who follows the F841 advice could remove the symptom and keep the bug. The F841 in `missing_global` was hidden after the analysis. The one in `undefined_typo` is true and was kept.
6. **No outright false alarms appeared in this sample**, and the clean control stayed clean. With 20 programs, that does not rule out false alarms on other code.

## Limitations of this analysis

- 20 programs and 24 issues is small. The percentages above describe this sample only and should not be quoted as the accuracy of the app.
- The programs and the issue lists were written by an AI assistant and me, not collected from real students, and one person decided what counts as an issue.
- The explanations were read by me, not rated by two raters, so "matches the mistake" is a judgement.
- The first run used rule groups E, F and W only. Three rules were added later (see below), so the first-run numbers describe the earlier setup.

## System limitations (for the final report)

- Python only, one file at a time, and no code is executed, so runtime behaviour is never observed.
- Static analysis cannot find every bug. This analysis shows that it finds few of the bugs that depend on types, values or program flow.
- Ruff and Radon only run when the syntax is valid, and Python reports only the first syntax error.
- Explanations are fixed templates for 31 rules and 11 kinds of syntax error. Other rules get a generic text.
- Only 10 of the 31 rule explanations have been rated by people.
- The optional model wording only covers Ruff findings, takes about 9 s per finding on CPU, and scored lower than the templates in a blind comparison (2.48 against 2.83 out of 3, 10 items, 2 raters).
- The labelled evaluation scores show that the integration is correct, not how accurate Ruff is in general.

## Changes made after this analysis

- Added an explanation template for F823 (a variable read before it is set inside a function), with a test that fails if it is missing.
- F841 is now hidden on a line where F823 is also reported, because it repeated the same mistake and suggested deleting the line. F841 on other lines is unchanged, and a test checks this.
- Re-run after the F823 change (4 December): 225 tests pass (220 before). The labelled evaluation was unchanged (362 of 362 findings, no extra findings, 109 clean files without findings). In this analysis, `missing_global` now shows only F823 on line 5. All other programs gave the same result as before.
- The new F823 explanation has not been rated by people. The 10 of 24 issues reported does not change, because F823 was already reported before the fix.

### Rules added on 17 December

- Three specific stable Ruff rules were added: B006 (mutable default argument), A001 (a name that hides a built-in) and SIM222 (a condition like `x == "1" or "2"` that is always true). Whole rule groups were not added, and the spacing rules (E225, E231, E305) were left out because in the Ruff version I checked (0.16.9) they are preview rules, which can change between versions.
- Each rule has its own explanation template (31 in total), is shown as a warning, and has tests. For SIM222 the suggestion does not say that Ruff can fix it automatically: in the version I checked, Ruff's automatic fix replaces the condition with `True`, which keeps the bug.
- Re-run on the same 20 programs: the app now reports 14 of 24 issues (10 before).

| Kind of issue | Issues | Reported before | Reported now |
|---|---|---|---|
| Syntax errors | 4 | 4 | 4 |
| Runtime bugs | 6 | 2 | 2 |
| Logic bugs | 4 | 0 | 2 |
| Style and robustness | 7 | 2 | 4 |
| Mixed program | 3 | 2 | 2 |
| **All** | **24** | **10** | **14** |

- Still not reported (10): the wrong type from `input()`, the off-by-one range, division by an empty list, the text plus number, the loop that never ends, the early return, the function that always returns 4, and the three spacing issues. Running Ruff with all of its rules (stable and preview, version 0.16.9) did not report the real problem in any of the first seven; the spacing issues are only found by preview rules.
- On real files, the new A001 rule reported `open = ...` on line 35 of `real_geek_whatsapp_monitor.py`. This is correct, because the name hides the built-in `open`. The real-file labels had been made for E, F and W only, so I added the finding to the label with a note. It is counted as a true finding, not a false alarm.
- 48 new labelled files were added (13 flawed files for each of the three rules and 9 near-miss files such as `items=None` with an `is None` check, `self.list = []` and `name = user or "anonymous"`). The labels come from the edit applied to each base program. All 39 findings were reported and none of the 9 near-miss files got a finding. Across all four sets, 402 of 402 expected findings were reported, with no extra findings and no findings on 118 clean files. 235 tests pass.
- **Caveat:** I chose these three rules after seeing which of the 20 programs were missed. The improvement from 10 to 14 on those same programs therefore shows that the rules fire as intended, not that the app is better on other code. The new labelled files test the same thing. They also have 100% scores by construction.

## Possible follow-ups (not done yet)

1. Test the three added rules on fresh beginner programs that were written without looking at the rule list.
2. Repeat this analysis on real beginner code from a public source with a permissive licence.
3. Rate the remaining explanations, including F823, B006, A001 and SIM222, with the same rubric and two raters.
4. Decide about the spacing rules only if they are stable in the Ruff version in use.