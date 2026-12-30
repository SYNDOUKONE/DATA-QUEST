from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIResponse:
    content: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model: str
    provider: str = "mistral"


class AIProviderError(Exception):
    pass


class AIProviderUnavailable(AIProviderError):
    pass


class AIQuotaExceeded(AIProviderError):
    pass


class AIProvider(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str,
        max_tokens: int,
        json_mode: bool = False,
    ) -> AIResponse:
        raise NotImplementedError
