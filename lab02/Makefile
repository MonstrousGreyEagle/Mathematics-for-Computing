PYTHON ?= python3
ROOT := $(shell cd "$$(dirname "$(MAKEFILE_LIST)")" 2>/dev/null && pwd -P)
PYTHON_CMD := $(if $(findstring /,$(PYTHON)),$(shell cd "$$(dirname "$(PYTHON)")" 2>/dev/null && pwd -P)/$(notdir $(PYTHON)),$(shell command -v "$(PYTHON)" 2>/dev/null || printf '%s' "$(PYTHON)"))
REPORT_PYTHON := $(if $(wildcard $(ROOT)/.venv/bin/python),$(ROOT)/.venv/bin/python,$(PYTHON_CMD))
.DEFAULT_GOAL := help
.PHONY: help install test demo experiments report

help:
	@printf '%s\n' 'make install       Install project and lab dependencies' 'make test          Run pytest' 'make demo          Run checkpoint examples' 'make experiments   Regenerate data/ and figures/' 'make report        Build report.pdf from DOCX + figures + checkpoints, then emit TeX'

install:
	cd "$(ROOT)" && "$(PYTHON_CMD)" -m pip install -e '.[experiments,test,docx]'

test:
	cd "$(ROOT)" && "$(PYTHON_CMD)" -m pytest

demo:
	cd "$(ROOT)" && "$(PYTHON_CMD)" demo.py

experiments:
	cd "$(ROOT)" && "$(PYTHON_CMD)" -m experiments.run_all

report:
	cd "$(ROOT)" && "$(REPORT_PYTHON)" make_report.py
