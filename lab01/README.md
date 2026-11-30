# CNBU101 Lab 01

Implementation and experiment artifacts for *Algebraic Structures and Modular
Algorithms*. Written answers to the handout's ACADEMIC questions are in
report/academic_answers.docx; the code and experiment tasks are implemented.
Part I code retained here covers overflow checking (I.1) and serial-number arithmetic (I.2).
Run `python -m experiments.lab_i` to choose either example from the Part I menu.

## Setup

Prerequisites: Python 3.10 or newer and `make`. Install the lab's Python
dependencies from the project folder:

```sh
make install
```

Run these commands from the lab folder that contains the `Makefile`. Running
`make` by itself lists the available targets.

For the Part A.3 well-definedness checks, start the Part A menu and choose
option 1 (standard library only):

```sh
python3 -m experiments.lab_a
```

Run all reproducible experiments:

```sh
make experiments
```

The scripts write CSV files under `data/` and plots under `figures/`. The report
also needs the Tectonic executable installed separately; follow the
[official Tectonic installation guide](https://tectonic-typesetting.github.io/book/latest/installation/)
for your operating system. Confirm it is available with
`tectonic --version` (or `~/.local/bin/tectonic --version` if installed there).
Build the report with:

```sh
make report
```

This runs the experiments first, then rebuilds `report/report.pdf`. The
generator writes
`report/lab01_report.tex` and includes the academic-answer appendix from
`report/academic_answers.docx`. `make install` installs the experiment,
testing, and academic-DOCX Python dependencies (NumPy, Matplotlib, pytest,
Hypothesis, and python-docx). Tectonic is an external LaTeX compiler rather
than a Python package.

Run the test suite, when available, with `make test`.

## Project files

- `README.md` explains setup, the `make` commands, and the project layout.
- `pyproject.toml` defines Python package metadata, install dependencies, and pytest configuration.
- `Makefile` gives short commands for setup, experiments, report generation, and tests; plain `make` lists them.
- `make_report.py` builds report content and generates and compiles its TeX wrapper.

The implementations in `src/` avoid `math.gcd`, modular-inverse `pow`,
three-argument `pow`, SymPy, and `numpy.linalg`.
