# Testing

## Automated test suite

The automated tests use Python's standard `unittest` framework and are stored in `tests/`.

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

The current suite covers selected database, account-isolation, encryption-at-rest, and upload-validation behavior. It does not yet provide comprehensive end-to-end coverage for the Streamlit UI, model quality, Windows installation, or upgrade/uninstall flows.

Optional static linting:

```bash
ruff check .
```

## Manual diagnostics

Scripts under `tools/diagnostics/` are opt-in developer utilities, not automated unit tests. They may call a local Ollama service and download or invoke models. Run them as modules from the repository root:

```bash
python -m tools.diagnostics.check_ollama_connection
python -m tools.diagnostics.check_ai_engine
python -m tools.diagnostics.check_retrieval
```

## Windows packaging checks

A successful GitHub Actions build verifies that the Python test suite passed and that the Windows bundle and Inno Setup installer compiled. It does not prove that the application installs and runs correctly on every target PC.

Before distributing a build, manually verify on a clean Windows 10/11 x64 environment:

1. Install the setup executable as a standard user.
2. Launch the application and complete first-run setup.
3. Confirm WebView2 and Ollama connectivity.
4. Import, search, open, download, and delete a sample document.
5. Ask a question and inspect the retrieved source passages.
6. Upgrade an existing installation and verify that user data is preserved.
7. Uninstall and confirm the documented data-retention behavior.

Never use real or sensitive documents for routine test runs.
