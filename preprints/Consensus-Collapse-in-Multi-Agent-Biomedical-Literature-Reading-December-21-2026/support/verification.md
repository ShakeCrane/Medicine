# Independent Verification Record

- **Date:** 2026-12-21 UTC
- **Source:** `OpenGoat-Rare-Diseases/pool/pool.sqlite3` exported to `support/dataset_tasks_anonymized.csv` (10,019 rows; zero credentials, zero copyrighted full texts).
- **Reproduction command:** `python3 support/experiment.py` (Python 3 stdlib only; exit code 0).
- **LaTeX build:** `tectonic -X compile build/source/main.tex` -> `article.pdf` (89,705 bytes, `amsart` house typography, exit code 0).
- **Numeric consistency:** Every count, percentage, 95% Wilson CI, and two-proportion $z$-test in `article.pdf` matches `support/experiment.log` and `support/audit_summary.json` verbatim.
