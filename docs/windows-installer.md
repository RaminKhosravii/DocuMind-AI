# Windows desktop installer

DocuMind AI can be packaged as a Windows desktop application using PyInstaller, pywebview, and Inno Setup 6. The installed app opens in its own application window; users do not need to open a browser manually.

## End-user requirements

- Windows 10 version 22H2 or Windows 11, 64-bit.
- Microsoft Edge WebView2 Runtime. It is already present on most supported Windows installations; install the Evergreen Runtime if missing.
- Internet access during first-run provisioning if Ollama or its models are not already installed.
- Enough free disk space and memory for the selected local models.

The first-run setup checks the local Ollama API. If Ollama is missing, it downloads the official Windows installer, verifies its Authenticode signature, and installs it for the current user. It then checks for the configured models and downloads missing ones.

The models currently used by the default configuration are:

```powershell
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

You can install Ollama and download the models manually before launching DocuMind AI if preferred.

## Build locally on Windows

Use Windows 10/11 x64 with:

- Python 3.11 x64, including the Python Launcher (`py`).
- Inno Setup 6: https://jrsoftware.org/isdl.php
- Internet access for initial dependency installation.

From the repository root, run:

```bat
build_windows.bat
```

The script creates an isolated `.build-venv`, installs runtime and packaging dependencies, generates the application icon, builds the desktop bundle with PyInstaller, creates the Inno Setup installer, and writes a SHA-256 checksum.

Expected outputs:

- Desktop bundle: `dist\DocuMindAI\DocuMindAI.exe`
- Installer: `installer\output\DocuMindAI-Setup-0.1.4.exe`
- Checksum: `installer\output\SHA256SUMS.txt`

## GitHub Actions

Open **Actions → Build Windows installer → Run workflow** to run automated tests and build a downloadable artifact. The pull-request workflow also verifies changes proposed for `main`.

The installer workflow currently creates a temporary workflow artifact. A permanent GitHub Release should only be published after the release build and manual smoke tests are reviewed.

## Signing and Windows warnings

The installer is unsigned unless a trusted Authenticode certificate is configured through the repository secrets:

- `DOCUMIND_SIGNING_CERT_BASE64`
- `DOCUMIND_SIGNING_CERT_PASSWORD`

A self-signed certificate does not establish public publisher trust. An unsigned installer may trigger Windows SmartScreen or Defender reputation warnings. Do not disable security software to install an untrusted executable.

## Required release smoke tests

A successful CI build confirms that the automated tests passed and that packaging completed. It does not prove that the installer works on every Windows computer.

Before distributing a build, test on clean Windows 10 and Windows 11 x64 environments:

1. Install as a standard user.
2. Launch the application and complete first-run setup.
3. Confirm WebView2 and Ollama connectivity.
4. Import, search, open, download, and delete a sample document.
5. Ask a question and inspect the retrieved source passages.
6. Upgrade an existing installation and verify that user data is preserved.
7. Uninstall and verify the documented data-retention behavior.

Use synthetic test documents, not sensitive personal or business records.
