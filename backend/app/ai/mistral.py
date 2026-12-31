import httpx

from app.ai.provider import AIProvider, AIProviderError, AIProviderUnavailable, AIResponse
from app.config import mistral_key_configured


class MistralProvider(AIProvider):
    def __init__(self, api_key: str | None, base_url: str, default_model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str,
        max_tokens: int,
        json_mode: bool = False,
    ) -> AIResponse:
        if not mistral_key_configured(self.api_key):
            raise AIProviderUnavailable("Mistral API key is not configured")

        payload: dict = {
            "model": model or self.default_model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.2,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            raise AIProviderUnavailable("Mistral API is unavailable") from error

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            usage = data["usage"]
            if isinstance(content, list):
                content = "".join(part.get("text", "") for part in content)
            return AIResponse(
                content=str(content),
                prompt_tokens=int(usage["prompt_tokens"]),
                completion_tokens=int(usage["completion_tokens"]),
                total_tokens=int(usage["total_tokens"]),
                model=str(data.get("model", model or self.default_model)),
            )
        except (KeyError, IndexError, TypeError, ValueError, httpx.HTTPError) as error:
            raise AIProviderError("Invalid response from Mistral API") from error
