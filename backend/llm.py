import os
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    def __init__(self, provider: str = "ollama"):
        self.provider = provider

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "openai":
            return self._generate_openai(system_prompt, user_prompt)

        if self.provider == "ollama":
            return self._generate_ollama(system_prompt, user_prompt)

        raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def _generate_openai(self, system_prompt: str, user_prompt: str) -> str:
        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to backend/.env or choose Ollama.")

        client = OpenAI(api_key=api_key)

        response = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        return response.output_text

    def _generate_ollama(self, system_prompt: str, user_prompt: str) -> str:
        import ollama

        model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

        try:
            response = ollama.chat(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response["message"]["content"]

        except Exception as exc:
            raise RuntimeError(
                f"Ollama failed using model '{model}'. Make sure Ollama is installed, "
                f"running, and the model is pulled. Original error: {str(exc)}"
            )
