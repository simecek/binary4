# Conditional-independence structures of four binary variables

Which patterns of conditional independence can occur among four binary random
variables? This repository contains the paper that answers the question, the
complete list as a data file, and the programs that check it.

> Šimeček P. *Conditional-independence structures of four binary variables.*
> Preprint, 2026. [Paper](paper/main.pdf) · [Supplement with the proofs](paper/supplement.pdf)

## Results in brief

- Up to renaming the variables, exactly **275** conditional-independence (CI)
  structures occur for four binary variables (3883 without renaming). Exactly
  **155** of them (2045) occur without zero probabilities.
- Each of the 275 types has a table of whole-number weights that represents
  it. For the 155 positive types all sixteen weights are positive.
- Every CI structure of four Gaussian variables with an invertible covariance
  matrix (53 types) also occurs for four binary variables without zero
  probabilities.
- For more variables this fails. A Gaussian example with five variables needs
  zero probabilities in every binary representation, and one with seven
  variables has no binary representation at all.

## The list of all types

[`paper/data/type_tables.csv`](paper/data/type_tables.csv) has one row for each
of the 275 types:

| Column | Meaning |
|---|---|
| `number` | number of the type in the paper: 1–53 regular Gaussian, 54–155 other positive types, 156–275 types that need zeros |
| `kind` | which of these three groups the type belongs to |
| `statements` | the CI statements that hold; all others fail |
| `w0000` … `w1111` | the weights of the sixteen cells x1x2x3x4; divide by their sum to get probabilities |

## Repository layout

```
paper/            the paper and the supplement (LaTeX, PDFs), the data files,
                  and four programs that check the results and write the figures
                  and tables; see paper/README.md
archived/paper/   programs and data of an earlier version of this work, which the
                  supplement cites: an independent check of the classification, and
                  the run of the solver Z3; see archived/paper/README.md
```

## Check the results

The four programs in `paper/` need only Python 3.10 or newer, without further
packages, and finish in less than a minute:

```bash
python3 paper/diagrams.py          # diagrams and example tables
python3 paper/rules.py             # the twelve rules: 1098 types -> 155
python3 paper/representations.py   # the 275 tables, Gaussian and larger examples
python3 paper/supports.py          # zero probabilities: 512 -> 337 types
```

The last step for tables with zeros (337 → 275 types) uses the solver Z3. This
command repeats it, together with an independent check of the other steps, in a
few minutes:

```bash
cd archived/paper
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r code/classification/requirements.txt
.venv/bin/python reproduce.py --full
```

Section S9 of the supplement says which program checks which result, and what
has to be trusted.

## Licence

The programs and data are available under the [MIT License](LICENSE). The text of
the paper and the supplement (their LaTeX sources and PDFs) is not covered by it;
copyright stays with the author.
