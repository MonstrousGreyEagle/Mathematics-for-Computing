PYTHON ?= python3
REPORT_PYTHON = $(if $(wildcard .venv/bin/python),.venv/bin/python,$(PYTHON))
.DEFAULT_GOAL := help
.PHONY: help install test demo experiments report

help:
	@printf '%s\n' 'make install       Install project and lab dependencies' 'make test          Run pytest' 'make demo          Run checkpoint examples' 'make experiments   Regenerate data/ and figures/' 'make report        Build report.pdf from DOCX + figures + checkpoints, then emit TeX'

install:
	$(PYTHON) -m pip install -e '.[experiments,test,docx]'

test:
	$(PYTHON) -m pytest

demo:
	$(PYTHON) demo.py

experiments:
	$(PYTHON) -m experiments.run_all

report:
	$(REPORT_PYTHON) make_report.py
