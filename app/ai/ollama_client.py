import json
import requests

from app.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
)


class OllamaClient:
    """Client for communicating with a local Ollama instance."""

    def __init__(self, model=None):
        self.base_url = OLLAMA_BASE_URL.rstrip("/")
        self.model = model or OLLAMA_MODEL
        self.timeout = OLLAMA_TIMEOUT

    def check_connection(self):
        """Check whether Ollama is accessible."""

        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=10,
            )
            response.raise_for_status()
            return True

        except requests.RequestException as exc:
            raise ConnectionError(
                f"Could not connect to Ollama: {exc}"
            ) from exc

    def generate(
        self,
        prompt,
        system=None,
        temperature=0.2,
    ):
        """Generate a text response."""

        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            result = response.json()

            return result["message"]["content"]

        except requests.Timeout as exc:
            raise TimeoutError(
                "Ollama request timed out."
            ) from exc

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Ollama API request failed: {exc}"
            ) from exc

        except (KeyError, ValueError) as exc:
            raise RuntimeError(
                "Unexpected response from Ollama."
            ) from exc

    def generate_json(self, prompt, system=None):
        """Generate and parse a JSON response."""

        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0,
            },
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            result = response.json()

            content = result["message"]["content"]

            return json.loads(content)

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Ollama API request failed: {exc}"
            ) from exc

        except (KeyError, ValueError) as exc:
            raise RuntimeError(
                f"Could not parse Ollama JSON response: {exc}"
            ) from exc