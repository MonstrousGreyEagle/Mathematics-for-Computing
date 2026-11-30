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

Experiments regenerate CSVs in `data/` and plots in `figures/`. Edit `report/academic.docx` as the report master; `make report` refreshes the code-derived checkpoint table and experiment figures, renders the academic DOCX with the checkpoint table to PDF, appends the four experiment figure PDFs, and writes the single combined `report/report.pdf`. It then generates `report/lab02_report.tex` from that PDF using a `pdfpages` wrapper so the TeX source retains the report, checkpoints, and figures together. Install the optional DOCX dependencies with `make install`.

The B.4 high-dimensional measurements in the CSV, figure, and report checkpoint table are seeded Monte Carlo sample estimates. They illustrate the expected trends and scale, so the handout's numerical checkpoint values are approximate and may differ slightly with the sample sequence.

Each `make report` run commits all current files under `lab02/` except `report/report.pdf`, then builds the PDF with that commit hash on its first page. The commit is local; push it separately if you want it sent to the configured GitHub remote. Automatic report commits use this repository's configured Git author.

## Layout

- `src/cnbu_la/`: vector, geometry, matrix, transform, system, application, modular, and Hill-cipher functions.
- `tests/`: runnable checkpoint and edge-case assertions.
- `experiments/`: deterministic simulations and tables.
- `report/`: academic solutions and experiment interpretation.

Run `python3 -m experiments.run_all` from this directory to regenerate every experiment output.
