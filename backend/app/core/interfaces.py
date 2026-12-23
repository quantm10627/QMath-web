"""Zero Vendor Lock-in interfaces for Rate Limiting, Storage, and LLM Providers."""
from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Tuple


class RateLimiterInterface(ABC):
    @abstractmethod
    async def check_and_increment(self, user_id: str, daily_limit: int) -> Tuple[bool, int, int]:
        """Return (allowed, used_today, daily_limit)."""


class StorageInterface(ABC):
    @abstractmethod
    async def save_asset(self, filename: str, content: bytes, content_type: str) -> str:
        """Store an asset and return its accessible URL."""


class LLMProviderInterface(ABC):
    provider_name: str = "base"

    @abstractmethod
    def is_available(self) -> bool:
        """Whether this provider has credentials/resources to run."""

    @abstractmethod
    async def stream_socratic(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> AsyncGenerator[str, None]:
        """Yield text chunks incrementally."""
        yield ""  # pragma: no cover


class LocalStorageAdapter(StorageInterface):
    async def save_asset(self, filename: str, content: bytes, content_type: str) -> str:
        return f"/assets/{filename}"
