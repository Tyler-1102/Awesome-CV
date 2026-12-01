.PHONY: examples resume.pdf cv.pdf coverletter.pdf test clean distclean
.PHONY: aws-logistics-resume aws-logistics-resume.pdf aws-logistics-coverletter aws-logistics-coverletter.pdf

LATEXMK = latexmk
PYTHON = python3

examples:
	$(LATEXMK)

resume.pdf cv.pdf coverletter.pdf:
	$(LATEXMK) examples/$(@:.pdf=.tex)

test: examples
	$(LATEXMK) -outdir=build/tests tests/fixtures/*.tex
	$(PYTHON) tests/check_pdfs.py

aws-logistics-resume: aws-logistics-resume.pdf

aws-logistics-coverletter: aws-logistics-coverletter.pdf

aws-logistics-resume.pdf aws-logistics-coverletter.pdf:
	TEXINPUTS="examples//:$${TEXINPUTS:-}" $(LATEXMK) examples/$(@:.pdf=.tex)

clean:
	$(LATEXMK) -c

distclean:
	$(LATEXMK) -C
