export SOURCE_DATE_EPOCH = 1797379200
export FORCE_SOURCE_DATE = 1
export TZ = UTC
PYTHON ?= python3
PDFLATEX ?= pdflatex
BIBTEX ?= bibtex
TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error

.PHONY: all check test verify paper

all: check paper

check: test verify

test:
	$(PYTHON) -m unittest discover -s tests -v

verify:
	$(PYTHON) certificate/verify.py

paper:
	cd paper && $(PDFLATEX) $(TEXFLAGS) main.tex
	cd paper && $(BIBTEX) main
	cd paper && $(PDFLATEX) $(TEXFLAGS) main.tex
	cd paper && $(PDFLATEX) $(TEXFLAGS) main.tex
	cd paper && $(PDFLATEX) $(TEXFLAGS) certificate.tex
	cd paper && $(PDFLATEX) $(TEXFLAGS) certificate.tex
