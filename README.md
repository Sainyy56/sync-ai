# Sync_Ai

**Switch models, not your source context.**

Sync AI is a local-first, retrieval-augmented generation (RAG) workspace for querying connected documents with evidence-backed answers. Index a Google Drive folder or local files once, then ask questions using different locally installed Ollama models against the same document knowledge base.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Inference-Ollama-black)](https://ollama.com/)
[![SQLite](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Last commit](https://img.shields.io/github/last-commit/Sainyy56/sync-ai)](https://github.com/Sainyy56/sync-ai/commits/main/)

[**Watch the demo**](https://drive.google.com/file/d/1tKMSQv40vdk1SpSo9M3b7e0LP3FBgaeA/view?usp=sharing) · [Quick start](#installation-and-local-setup) · [Architecture](#system-architecture) · [Evaluation](#evaluation-and-testing)

> **Project status:** Working single-user local prototype. The current implementation shares indexed documents across models and retains conversations in browser storage. It does not yet provide autonomous, cross-provider project memory, codebase agents, or multi-user workspaces.

## Table of contents

- [Introduction](#introduction)
- [The problem and solution](#the-problem-and-solution)
- [Key features](#key-features)
- [Screenshots and demo](#screenshots-and-demo)
- [Technology stack](#technology-stack)
- [System architecture](#system-architecture)
- [How Sync AI works](#how-sync-ai-works)
- [Project structure](#project-structure)
- [Installation and local setup](#installation-and-local-setup)
- [Environment variables](#environment-variables)
- [AI provider integration](#ai-provider-integration)
- [Memory architecture](#memory-architecture)
- [API reference](#api-reference)
- [Security and reliability](#security-and-reliability)
- [Evaluation and testing](#evaluation-and-testing)
- [Future roadmap](#future-roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

## Introduction

Changing AI models often means reintroducing the documents, requirements and decisions that informed the previous conversation. Sync AI explores a simpler approach: separate the knowledge base from the model that generates the answer.

The application was developed as an independent extension of Still Tutor for an AI platform engineering assignment. It combines document synchronization, local inference, hybrid retrieval and evidence verification in one browser-based workspace. The same indexed knowledge is available to each compatible Ollama chat model without rebuilding the index whenever the **chat** model changes.

For development workflows, the index can include specifications, design notes, project policies or other supported documents. Sync AI answers questions about these sources; it is not currently an IDE, coding agent, or automated repository connector.

## The problem and solution

| Conventional model-by-model workflow | Sync AI's current shared-context approach |
| --- | --- |
| Reattach or paste the same reference material when switching tools | Reuse one indexed document collection across supported local chat models |
| Context is buried in separate conversation threads | Keep locally saved conversations and searchable source documents in one workspace |
| Answers may lack traceable evidence | Return document names, page or section references, verified quotations and source links when available |
| Updated documents may leave older context behind | Run incremental synchronization to handle changes, renames and removals |
| Model output is commonly displayed immediately | Validate citations and request a second model judgment before displaying a grounded answer |

The shared layer today is **document knowledge**, with limited follow-up context—not a universal memory service that automatically learns from every assistant response.

## Key features

| Capability | Implementation |
| --- | --- |
| Local model selection | Discover installed Ollama chat models and select a model per request. Embedding and chat models are configured separately. |
| Google Drive connector | Read-only OAuth, recursive folder inventory, folder selection, native Google Docs export and file download. |
| Local document ingestion | Upload multiple supported files without requiring a Google Drive connection. |
| Multiple document formats | PDF, native Google Docs, DOCX, TXT (UTF-8 and Latin-1), Markdown, CSV and XLSX; table-aware parsing where available. |
| Scanned PDF support | Run local OCR using Tesseract for image-based pages. |
| Hybrid retrieval | Combine semantic cosine similarity, BM25 lexical scoring, title matches and term coverage. Filter by folder and individual documents. |
| Evidence-grounded answering | Generate structured answers, check quotations against retrieved chunks, verify support and relevance, repair invalid drafts and refuse unsupported answers. |
| Citation inspection | Expand supporting quotations, inspect indexed source excerpts and open available Google Drive links. |
| Incremental synchronization | Detect changed files and removed entries, reuse cached embeddings, report per-file outcomes and keep sync history. |
| Conversation management | Browser-local chat history, search by title, rename, delete, edit, regenerate, copy, export and local feedback. |
| Workspace experience | Collapsible navigation and conversation panel, light/dark Dusty Rose theme, fixed composer, scrollable chat and animated thinking state. |
| Operational metrics | Real indexed/failed document counts, chunk totals, query count, average latency and recent synchronization results. |
| Failure handling | Detect unsupported, empty, corrupt and password-protected documents; continue processing other files. |

**Current boundaries:** Google Drive is the only implemented remote connector. Ollama is the only model provider. Cross-provider memory, automatic extraction of conversations into memories, granular access control, full token streaming and durable background jobs are not implemented. Model verification is a reliability measure, not a guarantee of correctness.

## Screenshots and demo

### Video walkthrough

[**▶ Watch the Sync AI screen recording**](https://drive.google.com/file/d/1tKMSQv40vdk1SpSo9M3b7e0LP3FBgaeA/view?usp=sharing)

### Screenshots

Screenshot files have not yet been added to the repository. The following capture plan avoids broken image links until the assets are available.

| View | What to capture | Suggested filename |
| --- | --- | --- |
| Overview | Landing page and actual indexed-document metrics | `docs/screenshots/dashboard.png` |
| Main workspace | Chat composer, collapsible conversation list and source controls | `docs/screenshots/workspace.png` |
| AI conversation | A verified answer with an expanded citation | `docs/screenshots/verified-conversation.png` |
| Model selection | Installed Ollama models in the dropdown | `docs/screenshots/model-selection.png` |
| Shared document context | Document preview and source selection | `docs/screenshots/document-context.png` |
| Conversation history | Saved conversation list and an existing thread | `docs/screenshots/conversation-history.png` |
| Connectors | Selected Drive folder and synchronization result | `docs/screenshots/connectors.png` |
| Activity | Sync history and measured latency | `docs/screenshots/activity.png` |
| Dark theme | Workspace in dark mode with readable citations | `docs/screenshots/dark-workspace.png` |

<!-- Once uploaded, use Markdown image syntax with a descriptive alt text and the matching relative path. -->

Use the fictional sample documents when capturing screenshots. Hide account details, credentials, unrelated personal files and identifying folder links.

## Technology stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | HTML, CSS, vanilla JavaScript | Lightweight UI served without a separate frontend build or Node.js runtime |
| Backend | Python, FastAPI, Pydantic, Uvicorn | Typed HTTP requests, API routes, static hosting and local server |
| Data storage | SQLite, local filesystem, browser localStorage | Persist source metadata, chunks, vectors, cache and metrics; store local uploads and chat history |
| Local inference | Ollama, HTTPX | Generate embeddings and schema-constrained chat responses over HTTP |
| Chat models | Llama 3.2 3B (code default); Qwen 2.5 Coder 7B (tested alternative) | Model selection for grounded answers and verification |
| Embedding model | nomic-embed-text (default) | Vector representations for document and query similarity |
| Retrieval | FAISS, NumPy, in-code BM25 | Exact vector search with a NumPy fallback and lexical ranking |
| Document parsing | PyMuPDF, python-docx, openpyxl, Python CSV/text utilities | Extract text, PDF pages, document tables and spreadsheet rows |
| OCR | Tesseract | Extract text locally from scanned PDF pages |
| Remote connector | Google Drive API v3, Google OAuth client libraries | Read-only source access and document export |
| Testing | pytest, scripted live evaluation | Deterministic tests and a 33-case benchmark against the fictional sample corpus |
| Development | Git, virtual environments, requirements.txt | Versioned source and reproducible dependency installation |

## System architecture

The system runs as one local FastAPI application with a browser client, a local Ollama service and an optional Google Drive connection. There is no separately deployed vector database or frontend server.

```mermaid
flowchart TD
    User["User"] --> UI["Browser UI · static files"]
    UI <--> History["Browser localStorage · chats and preferences"]
    UI <-->|"HTTP / NDJSON"| API["FastAPI · app/main.py"]

    subgraph Sources["Document ingestion"]
        Drive["Google Drive API v3"]
        Upload["Local file uploads"]
        Parse["Format parsing / OCR"]
        Chunk["Page-aware chunking"]
        Drive -->|"Read-only OAuth"| Parse
        Upload --> Parse
        Parse --> Chunk
    end

    API -->|"Select folder / sync"| Drive
    API -->|"Upload"| Upload
    Upload --> Files["Local file storage"]
    Chunk --> Embed["Embedding client"]
    Embed <--> Ollama["Ollama · embeddings and chat"]
    Embed --> SQLite[("SQLite · documents, chunks, vectors, cache")]
    API --> Engine["Engine · retrieval and sync state"]
    Engine <--> SQLite
    Engine --> Rank["FAISS / NumPy + BM25 ranking"]
    Rank --> Gate["Evidence filtering and deduplication"]
    Gate --> Answer["Structured answer generation"]
    Answer <--> Ollama
    Answer --> Quotes["Quotation validation"]
    Quotes --> Verify["Model-based support verification"]
    Verify <--> Ollama
    Verify -->|"Accepted answer or refusal"| API
    Engine --> Stats[("SQLite · sync history and query metrics")]
    API --> Stats
```

The two SQLite nodes represent tables in the **same** database, not independent database services. FAISS is constructed from stored eligible vectors for each search; it is not a separately persisted index server.

## How Sync AI works

### 1. Build the knowledge base

1. Choose a Drive folder in **Connectors**, or select local files for upload.
2. Inventory eligible files; compare identifiers, modification timestamps, media types, embedding-model names and pipeline version with saved metadata.
3. Download or export changed files. Extract readable text and table rows; OCR image-based PDF pages when necessary.
4. Split content into page-aware chunks (140-word target, 30-word overlap by default). Remove repeated pages and suspicious instruction-bearing lines.
5. Embed missing chunks through Ollama in batches of up to 16. Reuse cached vectors when the content and embedding model match.
6. Persist metadata, chunks and vectors in SQLite, remove stale indexed records and report the synchronization results.

### 2. Ask a question

1. Open the **Workspace** and create or select a conversation.
2. Choose an installed chat model and optionally narrow the source folder or individual documents.
3. Submit a question. The UI displays a thinking indicator while the backend processes it.
4. For recognized follow-ups, prepend the most recent previous user question. Ordinary questions are used directly.
5. Embed the query, select eligible stored chunks and rank them using semantic and lexical signals.
6. Send selected evidence to Ollama with a structured-answer schema requiring supporting quotations.
7. Validate evidence IDs and quotation text; ask the same selected model in a separate call whether the proposed answer is relevant and supported. Repair invalid drafts for up to three generation attempts.
8. Return an accepted answer with citations, or a clear refusal if evidence or verification is insufficient.
9. Store the displayed conversation and feedback locally in the browser; record the query status and latency in SQLite.

Question/answer history is not automatically ingested into the document index. Choosing another chat model reuses the same index, while changing the embedding model requires resynchronization.

## Project structure

```text
sync-ai/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI routes and static app
│   ├── config.py            # Runtime settings and defaults
│   ├── engine.py            # SQLite, indexing, sync and retrieval eligibility
│   ├── drive.py             # Google Drive OAuth, inventory and download/export
│   ├── processing.py       # Format-aware document parsing
│   ├── ocr.py              # Local OCR
│   ├── chunker.py          # Page-aware chunk construction
│   ├── llm.py              # Ollama HTTP client
│   ├── retrieval.py        # Hybrid ranking and evidence selection
│   └── answering.py        # Grounded answer, quote checks and verifier
├── static/
│   ├── index.html          # Workspace UI
│   ├── app.js              # UI state, history and API requests
│   └── style.css           # Theme and layout
├── scripts/
│   └── evaluate.py         # Live 33-question evaluation
├── tests/
│   ├── test_sync.py         # Sync lifecycle and processing tests
│   ├── test_v2.py           # Retrieval, verification and isolation tests
│   └── test_citation_spans.py # Multi-sentence citation regression cases
├── docs/
│   └── TEST_PLAN.md        # Integration and UI verification plan
├── AGENTS.md               # Engineering conventions
├── AI_CONTEXT.md           # Project context for development assistants
├── PROGRESS.md             # Development history
├── README.md
├── requirements.txt
└── .gitignore
```

At runtime, `data/sync.sqlite`, `data/local_files/`, OAuth JSON files and local dependency caches are generated outside the tracked source tree. There is no Docker, Node package, or CI workflow in the reviewed repository.

## Installation and local setup

### Prerequisites

- Python 3.11 or later (development tests were run with Python 3.14.6 on macOS).
- Git and [Ollama](https://ollama.com/).
- Tesseract for scanned PDF OCR; optional for text-only documents.
- Google Cloud OAuth desktop credentials only if using the Drive connector.

The setup was exercised on macOS during development. Other operating systems may require different package installation commands.

### Clone and install

```bash
git clone https://github.com/Sainyy56/sync-ai.git
cd sync-ai

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On macOS with Homebrew, optionally install OCR support:

```bash
brew install tesseract
```

Use Tesseract as the supported setup path. The OCR module contains an Apple Vision fallback, but the Swift helper it expects is not present in the reviewed repository.

### Start Ollama and install models

Start the Ollama application, or run this if the service is not already running:

```bash
ollama serve
```

In a separate terminal:

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5-coder:7b
# Optional: the application's built-in default chat model
ollama pull llama3.2:3b
ollama list
```

Qwen 2.5 Coder 7B is recommended for reproducing the demonstrated evaluation. It was more reliable at structured citations in the targeted model comparison, but is slower and requires more resources.

### Connect Google Drive (optional)

1. Create or select a Google Cloud project and enable the Google Drive API.
2. Configure the OAuth consent screen and add your Google account as a test user if the app is in testing mode.
3. Create a **Desktop application** OAuth client. Save its downloaded credentials as `credentials.json` in the repository root.
4. Run:

```bash
./.venv/bin/python -m app.drive
```

Complete consent in the browser. The authorization utility creates `token.json` with read-only Drive scope. Keep both JSON files private.

Skip this step if using only local uploads.

### Run the app

From the repository root, with Ollama already running:

```bash
CHAT_MODEL=qwen2.5-coder:7b ./.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Workspace: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Interactive API documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

No separate frontend process is needed. In **Connectors**, save the Google Drive folder URL/ID and sync, or upload supported local files. Select a document or folder in the workspace and ask a question. Keep the server bound to loopback.

## Environment variables

The application reads environment variables directly from the process environment. It does **not** automatically load a `.env` file.

| Variable | Code default | Purpose |
| --- | --- | --- |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama service base URL |
| `EMBED_MODEL` | `nomic-embed-text` | Embedding model used for indexing and query vectors |
| `CHAT_MODEL` | `llama3.2:3b` | Default generation and verification model; UI can override it per request |
| `MIN_SIM` | `0.45` | Semantic similarity threshold used alongside lexical relevance |
| `GOOGLE_CLIENT` | `credentials.json` | Path to OAuth desktop client configuration |
| `GOOGLE_TOKEN` | `token.json` | Path to the authorized user's OAuth token file |
| `DRIVE_FOLDER_ID` | Unset | Optional Drive root fallback when no saved folder selection exists |

`IMG_MIN_SIM`, `HYBRID_SEARCH`, `VERIFY_ANSWERS` and `REPAIR_ANSWERS` are declared in configuration but not wired into the current active retrieval/answer path. They should not be treated as supported functional toggles. In particular, the verification and repair mechanisms remain enabled in the current code.

### Safe example configuration

The following is a suggested `.env.example` template, not an existing tracked file. Copy it to a local `.env` if desired, with no real OAuth secrets embedded:

```dotenv
OLLAMA_URL=http://127.0.0.1:11434
EMBED_MODEL=nomic-embed-text
CHAT_MODEL=qwen2.5-coder:7b
MIN_SIM=0.45
GOOGLE_CLIENT=credentials.json
GOOGLE_TOKEN=token.json
# DRIVE_FOLDER_ID=your-folder-id
```

For a trusted, locally created shell-compatible environment file, export the values before launching:

```bash
set -a
source .env
set +a
./.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Never commit the actual `.env`, OAuth credentials, token, source documents, data directory or evaluation results containing private excerpts.

## AI provider integration

Sync AI integrates with **Ollama**, not directly with OpenAI, Anthropic, Gemini or other hosted model APIs.

| Ollama endpoint | Use |
| --- | --- |
| `GET /api/tags` | Discover installed model names; models with "embed" in their name are filtered from the UI chat selector |
| `POST /api/embed` | Compute normalized embeddings using the configured model |
| `POST /api/chat` | Generate structured JSON answers and verification decisions |

The client uses HTTPX. Embedding text is prefixed for document or query use. Chat calls use a JSON schema, a low-temperature generation path (zero for answer and verification requests), and an 8,192-token context request. Model capabilities and available memory still determine runtime behavior.

The default model is configurable, and a chat model can be selected per request. The same model handles generation and the second verification call; this is **not** an independent verifier model or automatic model failover. Llama 3.2 3B and Qwen 2.5 Coder 7B were exercised in development. Other locally installed models must support the required structured outputs and be evaluated before relying on them.

## Memory architecture

The current implementation has two distinct forms of retained context.

| Layer | Location | Content and lifetime |
| --- | --- | --- |
| Shared document knowledge | `data/sync.sqlite` | Indexed document metadata, text chunks and embedding vectors, retained across server restarts |
| Conversation history | Browser localStorage | User/assistant messages, citations, chat titles and feedback, retained in that browser until deleted or storage is cleared |

### Database schema

| Table | Responsibility |
| --- | --- |
| `docs` | Document ID, JSON metadata, processing status and error message |
| `chunks` | Document reference, chunk text, page/section metadata and float32 vector BLOB |
| `cache` | Embeddings keyed by the hash of embedding-model name and chunk text |
| `state` | Key/value synchronization state, including the selected and indexed Drive roots |
| `sync_runs` | Run identifiers, timestamps, state, counts and per-file details |
| `query_stats` | Query timestamp, latency and result status |

The chunk-to-document relationship is maintained by document ID; the schema does not enforce a foreign key. Local upload bytes are stored under `data/local_files/`.

### Retrieval and context sharing

- Only successfully indexed, eligible documents are searched. Folder and document filters are an intersection.
- Vectors must match the configured embedding model and query dimension.
- FAISS performs normalized exact inner-product search; NumPy computes the equivalent score if FAISS cannot be imported.
- A weighted hybrid score combines cosine similarity (55%), normalized BM25/title score (32%) and term coverage (13%). The similarity and lexical gates suppress weak candidates.
- Evidence selection deduplicates identical normalized text, limits passages per document, and normally returns at most five chunks (up to eight for recognized broad/comparison questions).
- Browser history sends up to 12 recent messages, but the backend only uses the latest earlier user question for recognized elliptical follow-ups. Prior model replies are not treated as trusted evidence.

### Updating and fallback behavior

Index updates occur on explicit sync or local upload, not automatically from chat. Unchanged indexed files reuse their stored chunks; modified files replace prior chunks; deleted files are removed and unreferenced cache entries are pruned.

Native Docs export falls back to plain text if DOCX export fails. FAISS has a NumPy import fallback. Missing evidence, invalid quotations or rejected verification lead to retries or refusal, not an ungrounded model answer. There is no automatic hosted-provider fallback.

## API reference

All application endpoints are served by FastAPI on the same origin as the UI. The automatically generated OpenAPI reference is available at `/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/settings` | Selected/indexed folder, token-file presence and default model |
| GET | `/api/models` | Installed chat model names and default |
| POST | `/api/folder` | Validate and save a Drive folder ID or URL |
| POST | `/sync-drive` | Synchronous Drive sync with result counts |
| POST | `/api/sync/start` | Start a background Drive sync |
| GET | `/api/sync/status` | Current in-process sync status |
| GET | `/api/sync/history` | Recent persisted synchronization runs |
| POST | `/api/upload` | Multipart upload of local documents under the `files` field |
| GET | `/documents` | Document metadata, status and chunk counts |
| GET | `/api/documents/{doc_id}` | Indexed source preview (up to 100 chunks) |
| POST | `/ask` | Return a verified answer or refusal as JSON |
| POST | `/api/ask/stream` | NDJSON progress event followed by verified result/error |
| GET | `/api/metrics` | Counts, query latency and last synchronization |

### Example request

```bash
curl -s http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":"How many earned leaves does an intern get?","model":"qwen2.5-coder:7b"}'
```

Optional request fields: `folder`, `document_ids`, `history` and `model`. The response includes an answer, status, source names, citations and latency, with a refusal reason when applicable. The example requires the relevant sample document to be indexed; its output is not guaranteed.

## Security and reliability

### Implemented protections

- **Read-only OAuth:** Drive scope is restricted to reading, and credentials/tokens are excluded from Git. The authorization utility writes the token with owner-only permissions on supported systems.
- **Scope filtering:** folders named `Restricted` are excluded by application convention; archived material is normally omitted unless the query or filters explicitly request it. Selected and indexed root mismatch prevents old Drive content from entering retrieval or previews.
- **Input bounds:** question length is capped at 2,000 characters; history at 12 entries. Local uploads allow at most 20 files, 20 MiB per file and 100 MiB per batch. Expanded Office documents are capped at 80 MiB, and XLSX parsing limits rows per worksheet.
- **Untrusted content:** suspicious instruction-bearing lines are filtered and model prompts describe documents as untrusted evidence. Source text is rendered as text in the client rather than inserted as executable HTML.
- **Citation validation:** evidence IDs must be valid; quoted text must match normalized source text. If headings interrupt a multi-sentence quote, individually matching ordered sentences are accepted and displayed separately.
- **Support checks:** model-based verification judges factual support and question relevance. Invalid drafts are retried, then refused rather than presented as verified.
- **Failure isolation:** per-file parsing failures are represented explicitly; failed documents do not contribute searchable chunks. A process-level lock prevents concurrent sync operations.

### Runtime limits and honest caveats

- Local loopback operation is required for the intended security posture. The application has no user authentication, authorization middleware, multi-tenant isolation or production transport-security setup. Drive OAuth is connector authorization, not a login system.
- Folder names are conventions, not enforceable per-user access control. The SQLite data, source text and browser history are not application-encrypted. Host access and disk permissions matter.
- Ollama HTTP calls use configured timeouts: 5 seconds for model discovery, 120 seconds for embedding calls and 180 seconds for chat calls. OCR subprocesses have bounded execution time.
- Quotation checks do not prove truth or entailment. Model-based verification may accept incorrect statements, reject valid ones, or omit necessary facts. Prompt-injection filtering is defense in depth, not a complete security boundary.
- The UI streams status and the final verified result, not unverified answer tokens. Stop aborts client waiting; server-side inference may continue. Sync is an in-process worker rather than a durable job queue.
- Standalone images, locked PDFs and corrupt documents are not currently indexed. OCR requires a working local backend. Changing embeddings or folders requires a fresh sync; folder changes replace prior Drive indexing rather than creating multiple projects.
- Conversation history is scoped to the browser, not synchronized across devices. Model selection is per request, not parallel multi-agent orchestration.

## Evaluation and testing

### Observed development results

These are results from the author's live macOS test session on 30 December 2026, not an externally reproduced CI run.

| Check | Observed result |
| --- | --- |
| Automated pytest suite after citation regression tests | 13/13 passed (0.42 seconds; five non-blocking deprecation warnings) |
| Initial Drive ingestion | 15 discovered; 11 indexed, four expected failures; 54 chunks |
| Initial sync duration | Approximately 18.30 seconds |
| First full live RAG benchmark with Qwen 2.5 Coder 7B | 30/33 passed (90.91%) using automated screening |
| Three initially failing benchmark questions after fixes | All three passed individually, including broad compliance, SOP and refund summaries |
| Final complete benchmark after fixes | 33/33 passed (100% on the supplied benchmark) |

The benchmark evaluates question answering, citations, out-of-scope refusal, archived policies, OCR, tables, Latin-1 text and greetings against a fictional Nimbus Retail corpus. Regex-based checks are screening criteria; humans still need to review answers and sources. The four ingestion failures were expected edge cases: unsupported image, corrupt PDF, password-protected PDF and empty text file.

### Reproduce checks

```bash
./.venv/bin/python -m pytest -v
```

Unit tests use controlled fixtures and mocked models/embeddings where appropriate. They do not establish real-model correctness.

With the server running, the required sample dataset synced, and the Qwen model selected as the **server default**:

```bash
./.venv/bin/python scripts/evaluate.py --out evaluation-results.json
```

The benchmark script assumes the initial sample data before lifecycle edits. The sample corpus is provided separately as part of the assignment, not included in this repository. Keep report files private if they contain source excerpts.

See [docs/TEST_PLAN.md](docs/TEST_PLAN.md) for the remaining manual tests: update/rename/delete synchronization, model selection, browser persistence, uploads, archived-source filters and UI behavior.

## Future roadmap

The following items are proposed, not existing features.

- **Context beyond documents:** introduce explicit project records, durable conversation memory and user-controlled extraction of verified project decisions into a shared index.
- **Provider abstraction:** support additional model services and consistent capability discovery, with opt-in failover and privacy controls.
- **Developer integrations:** index repositories and structured project artifacts through explicit connectors; enable source links and version-aware context.
- **Reliability and speed:** reduce repeated inference work, add structured diagnostics, cross-model verification experiments and broader regression datasets.
- **Sync and access:** durable job processing, additional connectors, safer multi-user authentication and access-control enforcement.
- **Repository quality:** CI, dependency locking, a complete license, setup automation, screenshots and reproducible benchmark fixtures.

## Contributing

1. Fork the repository (when an appropriate license and contribution permissions are clarified).
2. Create a focused branch, e.g. `git switch -c feat/improve-retrieval`.
3. Review [AGENTS.md](AGENTS.md), [AI_CONTEXT.md](AI_CONTEXT.md), and [docs/TEST_PLAN.md](docs/TEST_PLAN.md).
4. Make focused changes, add tests, and run `./.venv/bin/python -m pytest -v`.
5. Update `PROGRESS.md` manually before committing, distinguishing mocked tests from live tests.
6. Open a pull request describing the behavior change, test evidence and known limitations.

Do not include OAuth tokens, private documents, credentials, private evaluation logs, local databases or environment directories in contributions. Treat retrieved document text as untrusted.

## License

No license file was present in the reviewed repository. Public visibility is not the same as an open-source license; reuse, redistribution and contribution permissions should be clarified with the author before relying on this code.

## Author

**Sainy Verma** — [GitHub @Sainyy56](https://github.com/Sainyy56)

Built as an independent AI platform engineering project, with an emphasis on local inference, document-grounded context and verifiable responses.

## Final Evaluation

13/13 unit tests, 33/33 benchmark questions and 4/4 lifecycle query tests passed.

[Full evaluation report](docs/EVALUATION.md)
