"""Cliente real contra Google Gemini."""
import config
from llm.base import LLMClient


class GeminiLLMClient(LLMClient):
    def __init__(self):
        if not config.GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY no configurada. Definila en context_compiler/.env "
                "o usa el MockLLMClient para pruebas sin API."
            )
        import google.generativeai as genai
        genai.configure(api_key=config.GEMINI_API_KEY)
        self._model = genai.GenerativeModel(config.GEMINI_MODEL)

    def generate(self, prompt: str) -> str:
        response = self._model.generate_content(prompt)
        return response.text
