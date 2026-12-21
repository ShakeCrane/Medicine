# AGENTS.md — Repository Governance (`ShakeCrane/Medicine`)

1. **Strict Evidence & Reproducibility:** Every quantitative claim in `preprints/*/` must be reproduced from anonymized, committed data in `support/` via a zero-secret script (`support/experiment.py`) with logged output (`support/experiment.log`).
2. **Medical Honesty Boundary:** Never frame literature co-occurrence or multi-agent text-reading consensus as clinical proof of drug safety or therapeutic efficacy. Always retain an explicit non-clinical disclaimer.
3. **Privacy & Copyright Hygiene:** Never commit raw API keys, credentials, patient PII, or full copyrighted publisher texts. Commit only anonymized metadata, aggregate tables, and verification scripts.
4. **Canonical Layout:** Mirror `ShakeCrane/Mathematics` (`preprints/<Title-Date>/{README.md, article.pdf, build/source/main.tex, support/}`, `submission/<Title>/`, `docs/`).
