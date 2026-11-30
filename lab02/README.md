# CNBU101 Lab 02

Implementation, experiments, and report for *Vector Spaces, Matrices and Linear Systems*. All core algorithms use Python lists and `fractions.Fraction`; NumPy is confined to the Hilbert-matrix condition-number experiment.

## Setup and commands

Use Python 3.10 or newer. Create an isolated environment and install dependencies:

```sh
python3 -m venv .venv
make PYTHON=.venv/bin/python install
make PYTHON=.venv/bin/python test
make PYTHON=.venv/bin/python demo
make PYTHON=.venv/bin/python experiments
make PYTHON=.venv/bin/python report
```

The Makefile resolves paths from its own location, so you can also run a target
from another directory, for example `make -f ../Makefile PYTHON=../.venv/bin/python test`
from `tests/`. To run one experiment directly from `tests/` with your active
environment, use `python ../experiments/b3_unit_balls.py`.

Experiments regenerate CSVs in `data/` and plots in `figures/`. Edit `report/academic.docx` as the report master; `make report` refreshes the code-derived checkpoint table and experiment figures, renders the academic DOCX with the checkpoint table to PDF, appends the four experiment figure PDFs, and writes the single combined `report/report.pdf`. It then generates `report/lab02_report.tex` from that PDF using a `pdfpages` wrapper so the TeX source retains the report, checkpoints, and figures together. Install the optional DOCX dependencies with `make install`.

The B.4 high-dimensional measurements in the CSV, figure, and report checkpoint table are seeded Monte Carlo sample estimates. They illustrate the expected trends and scale, so the handout's numerical checkpoint values are approximate and may differ slightly with the sample sequence.

Run `make report` on branch `lab02` to refresh the experiment artifacts, commit the current Lab 02 source inputs, push the source commit to GitHub, and build `report/report.pdf` with that source commit hash and its GitHub commit link on the first page. The generated `report/report.pdf` is removed from Git tracking and intentionally excluded from the source commit; it remains in the working tree after the build. For authentication, put a GitHub token with repository write access in `~/git_token`. The script reads it only through a temporary Git askpass helper and never stores it in the remote URL.

## Layout

- `src/cnbu_la/`: vector, geometry, matrix, transform, system, application, modular, and Hill-cipher functions.
- `tests/`: runnable checkpoint and edge-case assertions.
- `experiments/`: deterministic simulations and tables.
- `report/`: academic solutions and experiment interpretation.

Run `python3 -m experiments.run_all` from this directory to regenerate every experiment output.
