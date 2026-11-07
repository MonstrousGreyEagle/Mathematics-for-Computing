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

Experiments regenerate CSVs in `data/` and plots in `figures/`. The report source is `report/lab02_report.tex`; `make report` compiles it to `report/report.pdf` with Tectonic.

## Layout

- `src/cnbu_la/`: vector, geometry, matrix, transform, system, application, modular, and Hill-cipher functions.
- `tests/`: runnable checkpoint and edge-case assertions.
- `experiments/`: deterministic simulations and tables.
- `report/`: academic solutions and experiment interpretation.

Run `python3 -m experiments.run_all` from this directory to regenerate every experiment output.
