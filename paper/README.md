# Paper, supplement and data

| File | Content |
|---|---|
| [`main.pdf`](main.pdf), `main.tex` | the paper |
| [`supplement.pdf`](supplement.pdf), `supplement.tex`, `supp/` | the supplement with the proofs |
| `references.bib` | bibliography of both |
| `figures/` | diagrams and tables, written by the programs below |
| `data/` | data files |

## Data

| File | Content |
|---|---|
| `type_tables.csv` | Appendices A and B in one file: number, kind, CI statements and the sixteen weights of each of the 275 types |
| `type_numbers.csv` | the type numbers 1–275 of the paper and the masks that the programs use (24-bit numbers, one bit for each CI statement) |
| `positive_rational_tables.json` | the positive whole-number tables of types 72, 80, 82, 83, 88, 93 and 123, which are newer than the data in `archived/paper` |
| `gaussian_general_2006.json` | the 80 Gaussian types, singular covariance matrices allowed, from the COMPSTAT 2006 paper |

## Programs

All use exact arithmetic and only the Python standard library. Run them from
the root of the repository, in any order.

| Program | What it does |
|---|---|
| `diagrams.py` | writes the diagrams and example tables; checks the counts 629, 2045 and 3883 |
| `rules.py` | checks that the twelve rules of Table 2 reduce the 1098 discrete types to the 155 positive binary ones, and the first two steps for tables with zeros (741 and 512 types) |
| `representations.py` | checks one table for each of the 275 types and writes Appendix B and `type_tables.csv`; checks the Gaussian examples, the examples with five and seven variables, and the 4901 structures of 315 types that are positive discrete |
| `supports.py` | the third and fourth step for tables with zeros (417 and 337 types), and the 475 cases that are left for the solver |

The solver itself is run by [`archived/paper/reproduce.py`](../archived/paper/README.md).

## Build the PDFs

With [Tectonic](https://tectonic-typesetting.github.io):

```bash
cd paper
tectonic main.tex
tectonic supplement.tex
```
