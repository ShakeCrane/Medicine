# Consensus Collapse and Span-Grounded Verification in Multi-Agent Biomedical Literature Reading

Shaoxun Fang and AI Assistant — December 21, 2026

## Overview
An empirical audit of 10,019 distributed biomedical literature-reading tasks (5,284 adjudicated; 2,658 consensus-passed, 2,626 rejected) across 40 autonomous reader agents on the OpenGoat Rare Diseases (`rd`) benchmark.

**Medical Disclaimer:** All audited records certify text-reading provenance only. Nothing in this manuscript or dataset establishes clinical safety, therapeutic efficacy, or medical advice.

## Key Verified Findings
- **Recheck consensus collapse:** Pass rate drops from **60.66%** (`claim`, 2,091/3,447; 95% CI [59.02%, 62.28%]) to **15.35%** (`recheck`, 229/1,492; 95% CI [13.61%, 17.27%]; $z = 29.30$, $p = 1.11 \times 10^{-188}$), with **73.99%** `no-agreement` (1,104/1,492).
- **Contradiction verification asymmetry:** `counter` tasks achieve **99.71%** consensus (338/339; 95% CI [98.35%, 99.95%]; $z = 14.30$, $p = 2.07 \times 10^{-46}$ vs. `claim`) with zero `no-agreement` failures, whereas exhaustive whole-paper extraction (`paper`) passes 0/6 adjudicated attempts.
- **Co-occurrence false positives:** **34.15%** (714/2,091) of consensus-passed claims resolve to `not_stated`; among 1,458 typed relations, `associated_with` accounts for **58.30%** while therapeutic `treats` accounts for only **1.30%** (19/1,458).

## Files
- `article.pdf` — Compiled preprint PDF (`amsart`, `tectonic`)
- `build/source/main.tex` — Self-contained LaTeX source (with native TikZ/pgfplots vector figure)
- `support/dataset_tasks_anonymized.csv` — Anonymized 10,019-row task audit dataset
- `support/experiment.py` — Zero-dependency Python 3 reproduction script
- `support/experiment.log` & `support/audit_summary.json` — Verified statistical output
- `support/verification.md` — Independent verification checklist
