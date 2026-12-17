# Extra rules evaluation set: dataset card

48 files. Built by `generate_extra_rules.py` (seed 2027), reusing the 26 base programs of `generate_dataset.py`.

- 13 flawed files for each of B006, A001 and SIM222, and 9 near-miss files that look similar but are correct.
- Labels come from the edit applied to each base, not from Ruff output. Ruff was run afterwards only to catch design mistakes. Disagreements found: 0.
- The rules were chosen after seeing which mistakes the E, F and W rules missed on 20 hand-written programs, so this set shows the new rules work as intended; it does not show they were the right choice.
- Known limits: short programs; each flawed file has one finding; B006 only as a module-level function; other uses of these rules (methods, lambdas, nested functions) are not covered.
