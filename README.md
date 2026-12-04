# Group 14 - End of Year Project

This repository contains our group project.

## Team Collaboration
Each member will work on a separate feature branch.

All completed work will be reviewed before
being merged into the main branch.

## Run the EIDO classroom demo

From the repository root in PowerShell, using Python 3.13:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-runtime.txt
$env:EIDO_MODE = 'demo'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://127.0.0.1:8501`, choose a provider, and open the chat bubble. Use the sidebar to switch providers or return Home. Each provider has an **Analyse a bill** panel for synthetic PDF or UTF-8 TXT bills. Demo answers use fictional classroom material. The JPS screen also has its original fictional calculator.

An unset `EIDO_MODE` defaults to production. The production registry is empty pending human approval. Production can still direct users to official support and apply urgent-safety routing. The [activation report](docs/production_activation.md) records verification results and the demonstration walkthrough.

The default AI engine is local TF-IDF retrieval. Set `$env:EIDO_AI_MODE = 'qwen'` for Qwen-assisted assembly of verified excerpts, or `$env:EIDO_AI_MODE = 'hybrid'` to also enable semantic retrieval. Leave `EIDO_MODE='demo'` for the fictional classroom corpus. Both optional modes fall back to retrieval when the local model is unavailable. The [local Ollama setup and instructor report](docs/ollama_integration.md) gives exact commands, measured comparisons and review status.

Run the full local regression suite with `python -m unittest discover -s tests` in the same Python environment.

- [Demo walkthrough and mode selection](docs/user_guide.md)
- [Bill charts and browser walkthrough](docs/bill_analytics.md)
- [Pitch traceability and snapshot recovery](docs/prototype_scope.md)
- [Prototype evaluation and satisfaction instrument](docs/scope_evaluation.md)
- [Source approval decisions](docs/source_review_manifest.md) and [provider topic coverage](docs/production_coverage.md)
- [Backend architecture and Python interfaces](docs/architecture.md)
- [Document approval and data handling](docs/data_notes.md)
- [Production source inventory](docs/sources.md)
- [TF-IDF comparison and threshold sweep](docs/tfidf_evaluation.md)
- [Original keyword baseline](docs/keyword_baseline.md)
- [Known limitations](docs/limitations.md)
