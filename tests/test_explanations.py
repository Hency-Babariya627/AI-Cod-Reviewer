import pytest

from analyzers.ruff_check import _EXPLANATIONS, _GENERIC, run_ruff

# The 25 rules covered by the evaluation set, plus star-import rules
# that beginners meet often.
REPORTABLE_RULES = [
    "E401", "E402", "E501", "E701", "E702", "E703", "E711", "E712",
    "E713", "E714", "E721", "E722", "E731", "E741",
    "F401", "F541", "F632", "F811", "F821", "F841",
    "W191", "W291", "W292", "W293", "W605",
    "F403", "F405", "F823", "B006", "A001", "SIM222",
]


@pytest.mark.parametrize("rule", REPORTABLE_RULES)
def test_rule_has_its_own_explanation(rule):
    assert rule in _EXPLANATIONS, f"{rule} would show the generic text"


@pytest.mark.parametrize("rule", sorted(_EXPLANATIONS))
def test_explanation_is_complete(rule):
    explanation, suggestion = _EXPLANATIONS[rule]
    assert explanation.strip() and suggestion.strip()
    assert (explanation, suggestion) != _GENERIC


def test_new_template_reaches_the_user():
    findings, error = run_ruff("items = [1]\nif not 1 in items:\n    pass\n")
    assert error is None
    match = [f for f in findings if f.rule == "E713"]
    assert match, "Ruff did not report E713"
    assert match[0].explanation == _EXPLANATIONS["E713"][0]
    
def test_f823_reaches_the_user():
    code = "counter = 0\n\n\ndef add():\n    counter = counter + 1\n\n\nadd()\n"
    findings, error = run_ruff(code)
    assert error is None
    match = [f for f in findings if f.rule == "F823"]
    assert match, "Ruff did not report F823"
    assert match[0].explanation == _EXPLANATIONS["F823"][0]
    assert match[0].explanation != _GENERIC[0]


def test_f841_is_hidden_only_where_f823_is_on_the_same_line():
    code = "counter = 0\n\n\ndef add():\n    counter = counter + 1\n    unused = 5\n\n\nadd()\n"
    findings, error = run_ruff(code)
    assert error is None
    f841_lines = [f.line for f in findings if f.rule == "F841"]
    assert f841_lines == [6]


def test_f841_is_kept_when_there_is_no_f823():
    findings, error = run_ruff("def total():\n    result = 5 + 3\n    return 8\n")
    assert error is None
    assert [f for f in findings if f.rule == "F841"]
    
@pytest.mark.parametrize("rule, code", [
    ("B006", "def add(item, items=[]):\n    items.append(item)\n    return items\n"),
    ("A001", "list = [3, 1, 2]\nprint(list)\n"),
    ("SIM222", 'choice = input()\nif choice == "1" or "2":\n    print("valid")\n'),
])
def test_added_rule_reaches_the_user(rule, code):
    findings, error = run_ruff(code)
    assert error is None
    match = [f for f in findings if f.rule == rule]
    assert match, f"Ruff did not report {rule}"
    assert match[0].explanation == _EXPLANATIONS[rule][0]
    assert match[0].severity == "warning"


def test_always_true_condition_does_not_promise_an_automatic_fix():
    findings, error = run_ruff('choice = input()\nif choice == "1" or "2":\n    print("valid")\n')
    assert error is None
    match = [f for f in findings if f.rule == "SIM222"]
    assert match
    assert "automatically" not in match[0].suggestion