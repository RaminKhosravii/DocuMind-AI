# Architecture

## Design overview

DocuMind AI is currently a local desktop-oriented Python application. The Streamlit UI is the main application interface; the Windows launcher wraps it in a native window and starts the Streamlit server in a child process.

The root-level runtime modules are intentionally kept in place. Streamlit entry-point discovery, multiprocessing on Windows, and the existing PyInstaller build all rely on predictable module paths. Supporting code and project resources are grouped into dedicated directories without introducing a risky import-path migration.

## Runtime components

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit entry point, authentication screens, document library, and chat UI |
| `desktop_launcher.py` | Windows desktop entry point, logging, local server lifecycle, and WebView window |
| `first_run_setup.py` | First-run Ollama installation/service/model checks |
| `database.py` | SQLite schema, user operations, document persistence, encryption integration |
| `security.py` | Filename normalization and upload validation |
| `file_processor.py` | Text extraction from supported document formats |
| `ai_engine.py` | Chunking, retrieval, embeddings, and Ollama answer generation |
| `migrate_documents.py` | Interactive assignment of legacy unowned documents |

## Request and data flow

### Document ingestion

1. The UI receives an uploaded file.
2. `security.py` validates the name, size, signature, and supported container structure.
3. `file_processor.py` extracts text when the format is supported.
4. `database.py` stores metadata, extracted text, and original bytes under the authenticated user ID.
5. Stored document payloads are encrypted at rest.

### Question answering

1. The UI obtains the current user's readable documents.
2. `ai_engine.py` selects relevant chunks using the current retrieval pipeline.
3. The question and selected context are sent to the local Ollama API.
4. The generated response and available source passages are shown in the chat interface.

Model output is probabilistic and must not be treated as a guaranteed source of truth.

## Persistence and security boundaries

- SQLite data is stored in the local application data directory.
- Windows protects the data-encryption key with DPAPI for the current Windows user.
- The database and its matching key must be backed up together.
- Ollama is expected to listen on loopback only.
- Local encryption does not protect against malicious code running as the same user.

## Windows desktop process model

The desktop launcher starts Streamlit in a separate process. This is intentional: Streamlit's CLI installs signal handlers and must run on the main thread of its own process. The parent process monitors the local health endpoint, opens the WebView window, and stops the child process when the window closes.

## Packaging

- `build_windows.bat` orchestrates the Windows build.
- `scripts/build_icon.py` generates the application icon assets.
- PyInstaller collects the runtime and application resources into `dist/DocuMindAI`.
- `installer/DocuMindAI.iss` creates the Windows setup executable using Inno Setup.
- `.github/workflows/windows-installer.yml` runs automated verification and packaging on GitHub-hosted Windows runners.

The package layout and runtime module paths must be reviewed together when changing imports or moving root-level Python files.
