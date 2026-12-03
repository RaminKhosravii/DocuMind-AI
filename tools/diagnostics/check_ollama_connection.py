"""Check whether the configured local Ollama chat endpoint responds."""
import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "gemma3:1b"


def main() -> int:
    print("Checking local Ollama connection...")
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "user", "content": "سلام، فقط بگو اتصال موفق بود."}
                ],
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        print(response.json()["message"]["content"])
        return 0
    except (requests.RequestException, KeyError, ValueError) as error:
        print(f"Ollama diagnostic failed: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
