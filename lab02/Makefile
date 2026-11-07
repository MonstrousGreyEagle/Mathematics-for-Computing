PYTHON ?= python3
.DEFAULT_GOAL := help
.PHONY: help install test demo experiments report

help:
	@printf '%s\n' 'make install      Install project and lab dependencies' 'make test         Run pytest' 'make demo         Run checkpoint examples' 'make experiments  Regenerate data/ and figures/' 'make report       Build report/report.pdf'

install:
	$(PYTHON) -m pip install -e '.[experiments,test]'

test:
	$(PYTHON) -m pytest

demo:
	$(PYTHON) demo.py

experiments:
	$(PYTHON) -m experiments.run_all

report: experiments
	$(PYTHON) make_report.py
