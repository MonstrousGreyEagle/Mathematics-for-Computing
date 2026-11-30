PYTHON ?= python3
.DEFAULT_GOAL := help

.PHONY: help install experiments report test

help:
	@printf '%s\n' \
	  'make install      Install the package and experiment dependencies' \
	  'make experiments  Run all lab experiments' \
	  'make report       Run experiments and build report/report.pdf' \
	  'make test         Run the pytest suite'

install:
	$(PYTHON) -m pip install -e ".[experiments,test,docx]"

experiments:
	$(PYTHON) -m experiments.run_all

report: experiments
	$(PYTHON) make_report.py

test:
	$(PYTHON) -m pytest
