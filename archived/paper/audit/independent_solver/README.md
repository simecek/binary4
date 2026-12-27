# A second solver

The 475 cases that Z3 decides were also given to cvc5 1.3.4. It answered "no
solution" (`unsat`) for 362 of them and ran out of time for the other 113. It
never answered that a solution exists. This tests a second solver on the same
systems; it does not check how the systems were set up.

- `queries/` contains the 475 systems in SMT-LIB format, named
  `<mask of the type>_<support>.smt2`. `manifest.json` lists them with checksums.
- `results.jsonl` is the first run, stopped after 167 cases, all `unsat`.
  `bounded_results.jsonl` has the final answer for every case: these 167, and
  the others with a limit of three seconds each. `summary.json` counts them.

`prepare_queries.py` writes the systems again, in the environment of
`reproduce.py`. The solver needs its own environment. From `archived/paper`:

```bash
.venv/bin/python audit/independent_solver/prepare_queries.py
uv venv audit/independent_solver/.venv
uv pip install --python audit/independent_solver/.venv/bin/python -r audit/independent_solver/requirements.txt
audit/independent_solver/.venv/bin/python audit/independent_solver/run_cvc5.py      # long
audit/independent_solver/.venv/bin/python audit/independent_solver/run_bounded.py   # the rest, 3 s each
```
