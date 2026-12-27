# Independent check and solver run

These programs come from an earlier version of this work. The paper uses them
for two purposes: they check the classification independently of the programs
in [`paper/`](../../paper/README.md), and they contain the only run of the
solver Z3, which excludes the last 62 types when zero probabilities are
allowed. The supplement refers to them by their path, so the directory keeps
its name.

## Run

```bash
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r code/classification/requirements.txt
.venv/bin/python reproduce.py --full      # a few minutes
.venv/bin/python reproduce.py --quick     # tables and examples only, no solver
```

Python's own `venv` and `pip` work as well. Do not use `python -O`, because the
checks are assertions.

The programs run on a copy in `build/`. Logs and a summary go to a new
directory in `audit/`. A full run ends with `"status": "passed"` in
`audit/latest-full.json`.

## What `--full` checks

- the list of 18478 discrete CI structures (1098 types), rebuilt from the
  generators of Studený (2021), and the 629 regular Gaussian ones (53 types);
- the elimination by rules from 1098 to 155 positive binary types;
- the steps 1098 → 741 → 512 → 417 → 337 for tables with zeros;
- that Z3 finds no solution in any of the 475 remaining cases (62 types), which
  leaves 275 types;
- a table for each of the 155 and of the 275 types;
- the examples with five and seven variables, a bridge, and the lower bound of
  315 positive discrete types.

## Files

| Path | Content |
|---|---|
| `reproduce.py` | runs everything |
| `code/classification/` | rules, supports, solver inputs, tables |
| `code/gaussian/` | Gaussian structures and the larger examples |
| `code/verify_containments.py` | counts of structures and the bound for positive discrete types |
| `code/gaussian_construct.py` | finds a positive binary table for a given rational 4 × 4 covariance matrix |
| `data/` | tables for all types; correlation matrices for Recipe 2 (`symmetric_gaussian_representatives.json`); index of the types |
| `audit/human_exclusions/` | checks the three supports that the supplement settles by hand |
| `audit/independent_solver/` | the 475 cases given to a second solver, cvc5 |

Types are identified here by a mask, a 24-bit number with one bit for each CI
statement. [`paper/data/type_numbers.csv`](../../paper/data/type_numbers.csv)
translates masks to the type numbers of the paper.

In `data/positive_binary_ci4_representations.json` seven types have tables with
irrational weights. Whole-number tables for them were found later; they are in
[`paper/data/positive_rational_tables.json`](../../paper/data/positive_rational_tables.json).

## Names of the rules

The programs use an older numbering of the rules:

| In the programs | Row of Table 2 in the paper | Types left |
|---|---|---|
| Intersection | 1 | 369 |
| Binary weak transitivity | 2 | 218 |
| Proposition 3.2 | 3 | 178 |
| Proposition 4.4 | 4 | 173 |
| Proposition 4.5 | 5 | 172 |
| Proposition 4.6 | 6 | 166 |
| Propositions 3.4, 4.1 and 3.8 | 7, 8 and 9 | 159 |
| Proposition 4.2 | 10 | 158 |
| Proposition 3.7 | 11 | 156 |
| Proposition 3.9 | 12 | 155 |
