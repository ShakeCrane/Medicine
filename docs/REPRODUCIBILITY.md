# Reproducing Family 001

Use Python 3.10+ and Tectonic. From the repository root run

```sh
cd preprints/Task-Selection-and-Agreement-in-Multi-Agent-Biomedical-Literature-Reading-December-21-2026
python3 support/experiment.py
tectonic -X compile build/source/main.tex --outdir .
mv main.pdf article.pdf
```

See the [verification boundary](../preprints/Task-Selection-and-Agreement-in-Multi-Agent-Biomedical-Literature-Reading-December-21-2026/support/verification.md) for the distinction between public recounts and private provenance checks. PDF metadata can vary by build.
