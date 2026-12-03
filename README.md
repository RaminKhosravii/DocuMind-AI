# DocuMind AI

<p align="center">
  <strong>Local-first document management, retrieval, and AI-assisted Q&A.</strong>
</p>

<p align="center">
  <a href="https://github.com/RaminKhosravii/DocuMind-AI"><img src="https://img.shields.io/badge/status-in%20development-8B5CF6?style=for-the-badge" alt="In Development"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-1.66-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Ollama-local%20inference-black?style=for-the-badge" alt="Ollama">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
</p>

DocuMind AI is an experimental, local-first document assistant. It extracts text from common office and text formats, stores documents in a local SQLite database, retrieves relevant passages, and uses a locally running language model through [Ollama](https://ollama.com/) to answer questions grounded in those passages.

> **Project status: IN DEVELOPMENT.** DocuMind AI is an experimental open-source project under active development. Interfaces, internal APIs, and setup procedures may change. It is not production-ready and has not undergone an independent security audit.

## Contents

- [What it does](#what-it-does)
- [How it works](#how-it-works)
- [Supported formats](#supported-formats)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Windows desktop application](#windows-desktop-application)
- [Development](#development)
- [Testing](#testing)
- [Security and privacy](#security-and-privacy)
- [Documentation](#documentation)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## What it does

- **Local document library:** upload, search, inspect, download, and delete documents.
- **Text extraction:** read content from PDF, DOCX, XLSX, PPTX, TXT, Markdown, CSV, RTF, and LOG files.
- **Document Q&A:** ask questions about one document or the readable documents in an account.
- **Retrieval-assisted answers:** retrieve relevant passages and pass them to a local model as context.
- **Local inference:** communicate with an Ollama service on the same computer.
- **Account separation:** scope document operations to the authenticated local user.
- **Data protection:** encrypt stored document content and original file bytes; protect the Windows encryption key with DPAPI.
- **Persian interface:** right-to-left layout and bundled Vazirmatn fonts.
- **Windows desktop packaging:** optional standalone desktop launcher and installer.

The application does not currently provide cloud synchronization, multi-device accounts, persistent vector-database infrastructure, or guaranteed factual correctness.

## How it works

1. A user uploads a file through the Streamlit interface.
2. The upload validator checks the file and its type-specific structure.
3. The extraction layer reads supported document formats.
4. The database layer stores document metadata, extracted text, and original bytes in SQLite.
5. For a question, the retrieval layer selects relevant passages.
6. The local Ollama model receives the question and retrieved context and generates an answer.

Answers can still be incomplete or incorrect. Verify important conclusions against the original documents.

## Supported formats

| Format | Extension | Text extraction |
|---|---|---|
| PDF | `.pdf` | Yes |
| Microsoft Word | `.docx` | Yes |
| Microsoft Excel | `.xlsx` | Yes |
| Microsoft PowerPoint | `.pptx` | Yes |
| Plain text | `.txt` | Yes |
| Markdown | `.md` | Yes |
| CSV | `.csv` | Yes |
| Rich Text Format | `.rtf` | Yes |
| Log files | `.log` | Yes |

Other file types may be stored when accepted by the upload layer, but their text is not extracted.

## Project structure

The repository is organized by responsibility. Application entry points remain at the root to preserve the current Streamlit, Windows launcher, and PyInstaller build paths. Supporting documentation, tests, diagnostics, and packaging resources are grouped into dedicated directories.

```text
DocuMind-AI/
├── .github/
│   └── workflows/              # CI checks and Windows installer automation
├── archive/                    # Historical files kept for reference
├── assets/
│   └── fonts/                  # Bundled interface fonts and app icons
├── docs/                       # Persian guide, architecture, setup, testing, troubleshooting
├── installer/                  # Inno Setup definition and installer resources
├── scripts/                    # Build and signing helper scripts
├── tests/                      # Automated unit and security tests
├── tools/
│   └── diagnostics/            # Optional manual Ollama and retrieval diagnostics
├── app.py                      # Main Streamlit user interface
├── desktop_launcher.py         # Windows desktop application launcher
├── ai_engine.py                # Retrieval pipeline and local LLM interaction
├── database.py                 # SQLite persistence and account-scoped data access
├── file_processor.py           # Text extraction from supported document formats
├── security.py                 # Upload validation and security utilities
├── first_run_setup.py          # First-run Ollama and model setup
├── migrate_documents.py        # Legacy document migration utility
├── build_windows.bat           # Windows application and installer build
├── pyproject.toml              # Python project and tooling configuration
├── requirements.txt            # Runtime dependencies
├── requirements-build.txt      # Windows packaging dependencies
├── requirements-dev.txt        # Development and test dependencies
├── CONTRIBUTING.md             # Contribution and pull-request guidelines
├── SECURITY.md                 # Security vulnerability reporting policy
├── LICENSE                     # MIT open-source license
└── README.md                   # Project overview and quick start
```

Runtime data such as local databases, uploaded documents, and generated files is created on the user's machine and is not part of the public source tree. For a more detailed explanation of each module and directory, see [the repository structure guide](docs/project-structure.md) and [the architecture guide](docs/architecture.md).

## Requirements

### Run from source

- Python 3.10 or newer (Python 3.11 is used by the Windows CI build).
- [Ollama](https://ollama.com/) installed and running.
- Enough available memory and disk space for the selected language model and embedding model.
- Internet access for initial dependency and model downloads.

### Models

The current default setup uses:

- `qwen3:1.7b` for answer generation.
- `nomic-embed-text` for embeddings.

Model availability and performance depend on the local machine. Smaller models may produce less reliable answers.

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/RaminKhosravii/DocuMind-AI.git
cd DocuMind-AI
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Start Ollama and download the models

Install Ollama, start its local service, then run:

```bash
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

### 5. Start DocuMind AI

```bash
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

For environment-specific instructions, see [Development setup](docs/development.md) and [Troubleshooting](docs/troubleshooting.md).

## Windows desktop application

The repository includes a Windows desktop launcher built with pywebview, a PyInstaller packaging configuration, and an Inno Setup installer definition.

The desktop launcher starts the local Streamlit server in a separate process and opens it in an application window. On first launch, the setup flow checks the local Ollama service and required models; if Ollama is missing, it can download and verify the official installer before proceeding. Initial setup requires internet access.

**Build requirements:** Windows 10/11 x64, Python 3.11 x64, and Inno Setup 6.

Run the build from a Windows command prompt:

```bat
build_windows.bat
```

Expected outputs:

- Application bundle: `dist\DocuMindAI\`
- Installer: `installer\output\DocuMindAI-Setup-0.1.4.exe`
- Checksum: `installer\output\SHA256SUMS.txt`

Detailed steps and troubleshooting are in [Windows installer documentation](docs/windows-installer.md). A successful CI build confirms packaging, not a complete end-user installation test. The installer is unsigned unless a trusted code-signing certificate is configured; Windows may display SmartScreen warnings.

## Development

Install optional development tools:

```bash
python -m pip install -r requirements-dev.txt
```

Useful commands:

```bash
# Run the automated test suite
python -m unittest discover -s tests -v

# Compile-check Python modules
python -m compileall -q .

# Run static lint checks (optional development dependency)
ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Testing

The automated suite currently covers selected database, account-isolation, encryption-at-rest, and upload-validation behavior. It does not yet provide comprehensive end-to-end coverage for the Streamlit UI, model quality, Windows installation, or upgrade/uninstall flows.

Manual Ollama diagnostics are kept separate from automated tests under `tools/diagnostics/`. They require a running local Ollama service and may download or invoke models.

See [Testing guide](docs/testing.md).

## Security and privacy

- Document text and original file bytes are encrypted at rest with AES-256-GCM.
- On Windows, the data-encryption key is protected with the current user's Windows DPAPI.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes.
- Database operations are scoped to an authenticated user ID.
- Ollama communication is intended to remain on loopback (`127.0.0.1`); do not expose its API to untrusted networks.
- Keep the database and its matching DPAPI key file together in the user data directory. A database backup without its key cannot be restored.
- Local encryption does not protect against malware or an attacker already running as the same Windows user.
- Do not commit credentials, local databases, uploaded documents, logs, or private information.

Read [SECURITY.md](SECURITY.md) for the reporting policy. This project has not undergone an independent security audit.

## Documentation

- [Architecture and data flow](docs/architecture.md)
- [Development environment](docs/development.md)
- [Automated and manual testing](docs/testing.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Windows desktop installer](docs/windows-installer.md)
- [راهنمای فارسی پروژه](docs/README.fa.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Roadmap

- [x] Local document library and SQLite persistence
- [x] Text extraction for common office and text formats
- [x] Local Ollama-based question answering
- [x] Semantic and lexical retrieval
- [x] Local encryption for stored document content and file bytes
- [x] Windows desktop packaging workflow
- [ ] Persistent embedding cache
- [ ] Multi-step question decomposition and retrieval
- [ ] Evidence validation and answer-quality evaluation
- [ ] Page-level source references
- [ ] Broader automated UI and integration coverage
- [ ] Optional web application and synchronization

## Contributing

Issues, bug reports, documentation improvements, and focused pull requests are welcome. Keep changes scoped, explain the motivation, add or update tests where practical, and never include real user data or secrets.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).
