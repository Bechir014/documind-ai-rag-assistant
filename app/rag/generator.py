import httpx

from app.core.config import Settings, get_settings


class LLMUnavailableError(RuntimeError):
    pass


class Generator:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def generate(self, messages: list[dict[str, str]], source_texts: list[str]) -> str:
        if self.settings.llm_provider == "mock":
            if not source_texts:
                return "I could not find this information in the available documents."
            excerpt = source_texts[0].strip().replace("\n", " ")[:700]
            return f"Demo mode retrieved the following relevant passage: {excerpt} [S1]"
        headers = {"Content-Type": "application/json"}
        base_url = self.settings.llm_base_url.rstrip("/")
        if self.settings.llm_provider == "openai":
            if not self.settings.llm_api_key:
                raise LLMUnavailableError("DOCUMIND_LLM_API_KEY is required for the OpenAI provider.")
            headers["Authorization"] = f"Bearer {self.settings.llm_api_key}"
        elif self.settings.llm_provider == "ollama" and "localhost:11434" not in base_url:
            base_url = "http://localhost:11434/v1"
        try:
            response = httpx.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json={"model": self.settings.llm_model, "messages": messages, "temperature": 0},
                timeout=self.settings.llm_timeout_seconds,
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
            message = "The configured LLM provider is unavailable or returned an invalid response."
            raise LLMUnavailableError(message) from exc

    def generate_summary(self, messages: list[dict[str, str]], source_texts: list[str]) -> str:
        if self.settings.llm_provider != "mock":
            return self.generate(messages, source_texts)
        points = []
        for index, text in enumerate(source_texts[:5], 1):
            excerpt = " ".join(text.split())[:360].rstrip()
            points.append(f"- {excerpt} [S{index}]")
        return "Document overview (extractive demo mode):\n\n" + "\n".join(points)
