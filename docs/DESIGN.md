# Design Decisions

Last updated 17 December 2026 (Sprint 4).

## Architecture

Input (Streamlit) -> `review_code()` in `pipeline.py` -> syntax check ->
Ruff + Radon + `ast` overview -> `ReviewResult` -> displayed by `app.py`.

- Each analyzer is a separate module with no UI code, so it can be tested without Streamlit:
  `analyzers/syntax_check.py`, `analyzers/ruff_check.py`, `analyzers/radon_check.py`,
  `overview.py`, `findings.py`.
- `app.py` only handles input and display. `styles.py` holds the CSS and fixed HTML.
- The result of one review is stored together with the exact code it was run on.

## Key decisions

| Decision | Reason |
|---|---|
| Never execute submitted code | Untrusted input. `compile()`, Ruff (stdin), Radon and `ast.parse` only read text. One test per analyzer submits code that would create a file if it ran and checks that no file appears. |
| `compile()` for syntax, not `ast.parse` | Also catches errors such as `return` outside a function. |
| Ruff as a subprocess with `--isolated`, `--no-cache`, stdin | Ignores machine-specific config so results are repeatable; nothing is written to disk. |
| Call the `ruff` executable directly | Starting it through `python -m ruff` was about 40 times slower on the development machine (see measurement below). |
| Ruff rules `E,F,W` | Pyflakes and pycodestyle cover unused imports, undefined names and style. Complexity is left to Radon. |
| Severity: error / warning / info | Separates likely bugs (undefined names), probable mistakes (unused imports) and style advice. |
| Radon through its Python API | Parses text only and avoids process start-up cost. |
| Complexity flagged at score 6 or higher (Radon rank B) | Radon's convention, not a universal rule. The interface says so. |
| Tools return `(results, error)` | A failed tool is never shown as "no issues". |
| Ruff, Radon and the overview are skipped on syntax errors | Results on unparseable code can be incomplete or misleading. |
| Analyzers run once per click; the result stores its code | Prevents stale results: if the editor text differs from `result.code`, a warning replaces the results. |
| Common `Finding` format | Keeps source, rule, location, message, severity, explanation and suggestion together. |
| Overview built with `ast`, structure only | Needs no AI service. It lists imports, functions, classes and what runs, and says plainly that it cannot judge correctness. Its "uses" notes follow only functions defined in the same file. |
| Findings table in `findings.py` | One list of syntax, Ruff and flagged Radon findings, sorted by severity then line. A flagged function becomes a row with severity "info" because it is a hint, not an error. |
| Severity and Source filters | Severity is not enough: a Radon row would otherwise be hidden under "Style / info". |
| CSV cells that start with `=`, `+`, `-` or `@` get a leading quote | Stops spreadsheet programs from running submitted text as a formula. |
| Markdown tables instead of `st.dataframe` | Windows Application Control blocked `pyarrow` on the development machine, which `st.dataframe` needs. |
| Both pages ("Code Reviewer", "About") are tabs | Streamlit drops the state of widgets that are not drawn on a run, so a page switch would have erased the editor text. |
| Uploader handled before the text area is created | An upload fills the editor through session state, which can only be set before the widget exists. Containers keep the on-screen order. |
| Repeated Ruff findings grouped by rule | Ten long-line warnings become one entry instead of ten. |
| HTML in `styles.py` is fixed text; submitted text is escaped | Nothing from the submitted code is rendered as HTML, and Markdown characters in docstrings and defaults are escaped or shown inside code spans. |
| Upload limit 200 KB in the app, 1 MB in Streamlit's config | The app gives a friendly error for files between the two. |
| Explanations are rule-based templates in `ruff_check.py` and `syntax_check.py`, with a generic fallback | Works without an AI service and can be tested. A test fails if a rule in the evaluation set has no template. |
| Explanation quality checked with a 1 to 3 rubric by two raters, then rewritten and rated again | Follows the proposal's rubric (accuracy, clarity, actionability, unsupported claims). Unchanged controls were included to show rater noise. |
| Evaluation labels come from the edit made to each file, not from tool output | A label copied from the tool would make the score circular. Ruff was used only afterwards to catch design mistakes. |
| Optional model wording through local Ollama, off by default | Beginners may like more natural text, but the model can state false things. Local only, so no code leaves the machine; the standard template stays the trusted text. |
| Model gets only the rule, tool message, template text and one flagged line | Limits what is sent and limits what the model can invent. The prompt tells it to treat the line as data, not instructions. |
| Any failure (server off, timeout, bad answer) falls back to the standard explanation | A broken model must never leave a finding without an explanation. |
| Model layer uses `urllib` from the standard library, with a fake provider in tests | No new dependency, only http/https addresses allowed, and the 17 tests run without a network or a model. |
| Ruff rules `E,F,W` plus B006, A001 and SIM222 only | An error analysis on 20 beginner programs showed three common mistakes that E, F and W miss: mutable default arguments, names that hide built-ins, and `x == "1" or "2"`. Only these three specific stable rules were added, each with a template, tests and labelled files. Preview rules (spacing) were left out because they can change between Ruff versions. |
| F841 is hidden on a line where F823 is also reported | F841 repeated the same mistake and suggested deleting the line, which hides the real problem (a variable used before it is set). F841 on other lines is unchanged. |
| The SIM222 suggestion does not promise an automatic fix | In the Ruff version checked, the automatic fix replaces the condition with `True`, which keeps the bug. |

## Measured finding: Ruff start-up time

On the development machine (Windows 11, Python 3.13.9, Ruff 0.17.3):

- `python -m ruff --version`: 2.14 s. Calling `ruff.exe` directly: 0.049 s.
- Switching to the executable cut the test suite from 19.2 s to 2.07 s at the time.

These are single-machine measurements, not formal benchmarks. Formal runtime
evaluation is planned for Sprint 4.

## Measured finding: model wording

On the development machine (CPU only), one explanation from `llama3.2:3b` took 7.2 to 12.3 s
(mean 8.8 s over 10 rules). Capping the answer length did not make it faster.

Blind rating: 10 items, 2 raters, 1 to 3 scale, versions labelled A and B in a seeded random
order with the key hidden until both finished. Mean scores, standard text against model text:
accuracy 2.85 against 2.35, clarity 2.60 against 2.65, actionability 2.95 against 2.65, no
unsupported claims 2.90 against 2.25, overall 2.83 against 2.48. All six scores of 1 went to
the model. It said to use `is` where `==` was the fix (E712) and called two statements on one
line "not allowed" (E701). This is a small sample with an untuned prompt, so it is a finding
about this setup, not about models in general. Any change to the prompt or model needs a new
blind rating before any claim.

On beginner-style programs the app reports about half of what a reviewer would flag; see docs/ERROR_ANALYSIS.md

## Test status

235 automated tests pass (syntax, Ruff, Radon, pipeline, findings, overview, explanation coverage, explanation alignment with the real findings, syntax-error explanations, and the model-wording module).
Browser behaviour was checked manually.

The labelled evaluation (500 files in four sets, `python evaluate.py`) reported all 402 expected
findings with no extra findings, matched all 18 expected complexity flags, detected all 28 syntax
errors and gave no findings on 118 clean files. One A001 finding in the real files was added to the
labels after that rule was added (see `eval_data/real/labels_real.json`). These scores show that the
integration is correct; they do not show general accuracy, because the data is short, the labels come
from how the files were built, and the three newest rules were chosen after seeing which mistakes were
missed. Explanation quality was rated for 10 rules by two raters; see `docs/explanation_ratings/`.
An error analysis on beginner-style programs is in `docs/ERROR_ANALYSIS.md`.

The model-wording tests use a fake provider, so they never call a real model.