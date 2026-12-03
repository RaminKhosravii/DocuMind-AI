# Development setup

## Supported development environment

- Python 3.10 or newer; Python 3.11 is the CI and Windows packaging baseline.
- Git.
- Ollama for features that call the local language or embedding models.
- Windows 10/11 x64 for building and testing the desktop installer.

## Create an environment

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Configure Ollama

Install Ollama and make sure its local service is running. Download the configured models:

```bash
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

The application currently expects the Ollama API on `http://127.0.0.1:11434`. Do not expose this endpoint to untrusted networks.

## Run the application

```bash
python -m streamlit run app.py
```

## Local data

The desktop launcher stores writable application data under:

```text
%LOCALAPPDATA%\DocuMind AI\data
```

When running directly from source, the database module may use its configured local data directory. Do not add local database files or uploaded documents to version control.

## Build the Windows desktop installer

On Windows 10/11 x64, install Python 3.11 x64 and Inno Setup 6, then run:

```bat
build_windows.bat
```

See [windows-installer.md](windows-installer.md) for build outputs, signing configuration, and troubleshooting.
