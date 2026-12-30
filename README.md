# Numeric Assignment Contract

A small offline exact-number reference oracle for regression fixtures. An answer like `y=3; 4` cannot be treated as a purely positional list when the expected binding is `x=3; y=4` unless the task explicitly permits arbitrary root labels/order. A grader cannot infer that policy from the numbers alone.

Supply already-parsed entries (no natural-language parsing). The caller must distinguish explicit assignment labels from printed part markers such as `a)`.

```json
{
  "key": [{"label":"x","value":"3"},{"label":"y","value":"4"}],
  "answer": [{"kind":"assignment","label":"y","value":"3"},{"value":"4"}],
  "policy":"unknown"
}
```

`python numeric_assignment_contract.py < fixture.json` (PowerShell: `Get-Content fixture.json -Raw | python numeric_assignment_contract.py`)

- `strict`: match explicit labels to the key, then match bare values and part-marker entries to remaining key positions in order; duplicate or unknown assignment labels fail. Part-marker labels are decorative here, not variable identifiers.
- `optional`: all assignment labels and positions are explicitly optional; compare the exact multiset of numbers, including multiplicity.
- `unknown` (default): when the two policies disagree, return `review` rather than incorrectly assigning credit or marking an ambiguous answer wrong.

Values are finite ASCII decimal strings (including exponent notation) compared exactly, without binary-float rounding. No implicit tolerance, unit equivalence, symbolic algebra, free-text grading, or inference of policy from the prompt. This is a **fixture oracle**, not a production grading engine; the integration must route review appropriately. Exit 0 for a valid verdict; malformed fixture exit 2. Python 3.10+; no dependencies.

Run `python -m unittest -v` for synthetic regression fixtures including explicit/part label distinctions, unordered roots, and large exact decimals. No external model, student data, or upstream source is used.
