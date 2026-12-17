# Arm 7 — Risk map: wildlife hotspot prior over a known route

Arm 7 builds a wildlife-risk prior from Alberta Wildlife Watch carcass records (2017\u20132024 training years, 2025 held out for grading), scoring each 1 km route segment by density and species severity, with month priors, and converts the highest-risk band into a speed behaviour table.

Verification checks on a pulled sample of 52,285 records (years 2016\u20132025, geocoded share 1.000) gave: capture 0.618, AUC 0.888, month-conditioned capture 0.512 against the annual figure, and November share 0.168. The month-conditioned comparison did not meet its criterion in that check.

Entry point: `bib-riskmap.ipynb`. Full record: `bib-riskmap-build-note.md`. The Ontario observation template is `ontario-route-observations-template.csv`; the data licence note is `LICENCE-AWW.md`.
