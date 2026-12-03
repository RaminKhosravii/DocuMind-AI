# Contributing

Thank you for considering a contribution to DocuMind AI. The project is currently in **In Development** and remains experimental. Focused bug reports, documentation improvements, tests, and small maintainable changes are especially useful.

## Before you start

1. Search existing issues and pull requests to avoid duplicating work.
2. For a substantial change, open an issue first to discuss its scope.
3. Never include private documents, database files, API credentials, passwords, logs containing personal data, or other secrets.

## Development environment

Use Python 3.11 where possible.

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Some application workflows require a local Ollama service and the configured models. The automated unit tests should not require model downloads.

## Code guidelines

- Keep changes focused and avoid unrelated refactoring.
- Preserve the current user-scoped database access rules.
- Validate uploaded files before parsing or storing them.
- Keep Ollama bound to loopback unless a separately reviewed design requires otherwise.
- Do not log document contents, passwords, encryption keys, or authentication tokens.
- Prefer clear names, small functions, and explicit error handling.
- Update the relevant documentation when behavior, setup, or supported formats change.
- Keep runtime dependencies in `requirements.txt`; build-only dependencies belong in `requirements-build.txt`.

## Verification

Run these commands before submitting a pull request:

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
ruff check .
```

If your change affects the Windows desktop build, also build on Windows 10/11 x64 using `build_windows.bat`. Do not claim that a Windows installer was tested solely because it compiled in CI.

## Pull request checklist

- [ ] The change has a clear, limited purpose.
- [ ] Existing application behavior is preserved unless the change explicitly documents otherwise.
- [ ] Tests were added or updated where appropriate.
- [ ] Automated tests and compile checks pass.
- [ ] Documentation and screenshots are updated when useful.
- [ ] No secrets, personal data, local databases, or generated build artifacts are included.
- [ ] Windows packaging was checked if packaging-related files changed.

By contributing, you agree that your contributions are provided under the repository's MIT license.
