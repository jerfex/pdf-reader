import requests
from requests import Response


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434") -> None:
        self.base_url = base_url.rstrip("/")

    def _post_generate(self, prompt: str, model: str) -> str:
        response: Response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
        return payload.get("response", "")

    def ask(self, prompt: str, model: str) -> str:
        return self._post_generate(prompt=prompt, model=model)

    def summarize(self, text: str, model: str) -> str:
        prompt = (
            "Resuma o texto abaixo em português brasileiro, de forma clara e objetiva:\n\n"
            f"{text}"
        )
        return self._post_generate(prompt=prompt, model=model)

    def explain(self, text: str, model: str) -> str:
        prompt = (
            "Explique o texto abaixo em português brasileiro, com linguagem simples e exemplos quando útil:\n\n"
            f"{text}"
        )
        return self._post_generate(prompt=prompt, model=model)
