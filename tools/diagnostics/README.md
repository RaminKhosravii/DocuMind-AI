# Manual diagnostics

These scripts are optional developer utilities. They are not part of the automated test suite and may send prompts to the local Ollama service.

Run them as modules from the repository root:

- `python -m tools.diagnostics.check_ollama_connection`
- `python -m tools.diagnostics.check_ai_engine`
- `python -m tools.diagnostics.check_retrieval`

They require the configured Python dependencies and, where noted, a running local Ollama service with the relevant models already downloaded. Do not use sensitive documents or private prompts.
