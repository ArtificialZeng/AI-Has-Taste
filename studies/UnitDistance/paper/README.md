[English](README.md) · [简体中文](README.zh-CN.md) · [Study 034](../README.md#r034)

# A 395-vertex 4-critical faithful unit-distance graph of girth six

[Seven-page manuscript](main.pdf) · [LaTeX](main.tex) · [BibTeX](refs.bib) · [Compiled bibliography](main.bbl) · [Original note](../Unit395.pdf)

The paper develops the four examples in the existing archive. Appendix A specifies the 395-vertex graph in full. Section 2 gives a two-way coloring criterion for each attachment. Sections 3 and 4 separate the finite checks from the proof of exact distances. The comparison on page 1 refers to specific constructions. Minimum order and priority remain open.

**Status.** Research draft. No arXiv submission or external review is claimed. The original note has no personal byline. This edition leaves authorship open and records computational provenance in Section 5. It uses the published certificate results without a new numerical run.

## Build

Run `latexmk -pdf main.tex` in this directory with TeX Live, including newtx and TikZ. The figure is drawn in the source. The supplied `main.bbl` also allows two passes of `pdflatex main.tex` without BibTeX. Use `bibtex main` after the first pass if changing the references.

## Evidence

[Download the frozen proof archive](https://raw.githubusercontent.com/ArtificialZeng/AI-Has-Taste/6f46223f8687f022177b02005b5c314b04dfdc76/studies/UnitDistance/Unit395-proof.zip) and extract it. From the folder containing `check_all.py`, run `python3 check_all.py` with Python 3.9 or later. The optional command `lean formal/Proof.lean` uses Lean 4.32.2 and trusted native evaluation for the combinatorics. The exact geometry is separate. Both internal implementations share the data.

SHA-256 of the ZIP file

```
37b023dcde1f9b41e29dd44f00ff05c137ce315b85cc86c415342f7345f59cb9
```
