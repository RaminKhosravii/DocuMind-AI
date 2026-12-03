# Repository structure

The repository is organized by responsibility while preserving the root-level application entry points required by the current Streamlit and Windows packaging setup.

```text
.
├── .github/workflows/       CI and Windows packaging automation
├── assets/fonts/            Bundled interface fonts and app icons
├── docs/                    User, developer, architecture, and operations guides
├── installer/               Inno Setup definition
├── scripts/                 Build and signing utilities
├── tests/                   Automated, deterministic tests
├── tools/diagnostics/       Manual local-model diagnostics
├── app.py                   Streamlit application entry point
├── desktop_launcher.py      Windows desktop entry point
├── ai_engine.py             Retrieval and model integration
├── database.py              Persistence and account isolation
├── file_processor.py        Document extraction
├── security.py              Upload validation
├── first_run_setup.py       First-run Ollama setup
├── migrate_documents.py     Legacy document ownership migration
├── build_windows.bat        Windows packaging orchestration
├── pyproject.toml           Python tooling configuration
├── requirements*.txt        Runtime, build, and development dependencies
└── README.md                Project overview and quick start
```

## Why runtime modules remain at the root

Moving the current runtime modules into a new package would require coordinated changes to Streamlit imports, the desktop launcher's process setup, the PyInstaller collection rules, and installer resource paths. This organization pass deliberately groups documentation and developer tools first, while keeping runtime import paths stable. A future package migration should be a separate, fully tested change.
