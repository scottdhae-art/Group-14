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
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:EIDO_MODE = 'demo'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://127.0.0.1:8501`, choose a provider, and open the chat bubble. Demo answers use fictional classroom material. The JPS screen also has a fictional sample bill. An unset `EIDO_MODE` defaults to approved-source production mode. The current registry has no approved production documents.

Run the full local regression suite with `python -m unittest discover -s tests` in the same Python environment.

- [Demo walkthrough and mode selection](docs/user_guide.md)
- [Backend architecture and Python interfaces](docs/architecture.md)
- [Document approval and data handling](docs/data_notes.md)
- [TF-IDF comparison and threshold sweep](docs/tfidf_evaluation.md)
- [Original keyword baseline](docs/keyword_baseline.md)
- [Known limitations](docs/limitations.md)
