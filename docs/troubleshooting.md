# Troubleshooting

## The Streamlit page does not open

- Confirm that the Python environment is active.
- Install dependencies again with `python -m pip install -r requirements.txt`.
- Start the app from the repository root using `python -m streamlit run app.py`.
- Check whether another process is already using port 8501.

## Ollama is unavailable

- Open Ollama and wait for its local service to start.
- Check the service at `http://127.0.0.1:11434/api/tags`.
- Pull the configured models: `ollama pull qwen3:1.7b` and `ollama pull nomic-embed-text`.
- Do not expose the local Ollama API to public or untrusted networks.

## Model or embedding requests fail

- Confirm that the model names match the application's current configuration.
- Check available disk space and memory.
- Review the Ollama application logs.
- Retry after the model download has completed.

## Windows desktop startup fails

The desktop launcher writes logs under:

```text
%LOCALAPPDATA%\DocuMind AI\logs\startup.log
```

A fatal startup report may also be written to:

```text
%LOCALAPPDATA%\DocuMind AI\startup-error.txt
```

Check the log before reinstalling. Confirm that WebView2 Runtime is installed and that local security software has not blocked the application.

## Installer is flagged by Windows

The setup executable is unsigned unless a trusted Authenticode certificate is configured in the build environment. An unsigned executable can trigger SmartScreen or Defender reputation warnings. Do not disable antivirus protection to install an untrusted build. Obtain the installer from the official repository and verify its SHA-256 checksum.

## Database cannot be opened after restoring a backup

The encrypted database and its matching key file must be backed up together. On Windows, the key is protected for the original Windows user profile by DPAPI; copying the key to another user profile or computer may not make it decryptable. Keep a secure backup made using a supported migration process.
