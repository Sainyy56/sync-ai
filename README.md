# Sync AI — Connected knowledge, local intelligence

A local, single-user RAG workspace extending Still Tutor for the AI platform engineering assignment. Google Drive is read-only. Keep the server bound to localhost; this is not production authentication or tenant-level authorization.

## Upgrade an existing Mac installation
Stop Uvicorn with Ctrl+C. Back up the project and database before overwriting source files:
```sh
cd ~/Documents/sync-ai
ditto . ~/Documents/sync-ai-backup-$(date +%Y%m%d-%H%M%S)
unzip -o ~/Downloads/sync-ai-v2-update.zip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000, navigate to Connectors, confirm the selected folder and sync. If needed paste the existing Drive folder link and save it. The existing `token.json`, `credentials.json`, SQLite data and virtual environment are not included or overwritten. The next sync rebuilds outdated pipeline entries. Do not delete credentials.

## Fresh setup
Install Python 3.11+, Ollama and Tesseract (`brew install tesseract`).
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```
Enable Google Drive API in Google Cloud, configure consent and a test user, create a desktop OAuth client and save the downloaded JSON locally as credentials.json. Run `python -m app.drive` to authorize. Set the folder in Connectors or use `DRIVE_FOLDER_ID`. Keep credentials and token away from Git and chat. Ollama must be running; if already running do not start another instance.

## Architecture
Drive recursive inventory / local files → PDF, OCR, Docs export, Office or text parsing → table-aware chunks → batched Ollama embeddings → SQLite metadata and cache → FAISS exact cosine (NumPy fallback) + BM25 and title ranking → evidence gate and deduplication → grounded structured response → quote validation and independent verification → client citations.
Sync records changes, removes deleted files, excludes Restricted, hides Archive unless explicitly requested, and tracks progress and history. Folder switching hides old Drive content from retrieval until the selected folder is synced. Local uploads persist in data/local_files.
Web client stores chat history and feedback locally in browser storage; export, rename and delete conversations. It shows verified results rather than exposing unchecked tokens. Stop aborts the browser request; the local model may finish in the background. Model and source selection apply to the current request.

## Evaluation
```sh
./.venv/bin/python -m pytest -q
./.venv/bin/python scripts/evaluate.py
```
The 33-case baseline benchmark checks the initial Nimbus data with actual /ask responses; run it before modifying the dataset. It writes evaluation-results.json, including failures, source names, citations and latency. Regex checks are screening criteria, not a substitute for human evaluation. See docs/TEST_PLAN.md for lifecycle and UI tests.

## Limitations
No live Drive/Ollama/FAISS test or actual benchmark result is claimed for this update. Model verification can still incorrectly accept or reject an answer; prompt-injection filtering is defense in depth, not a security guarantee. Google Docs export and OCR must be verified on the Mac. Additional remote connectors and durable job scheduling are out of scope. Sync is in-process and may be interrupted if the server stops; re-run sync. Source previews show indexed excerpts, not a full document renderer.
