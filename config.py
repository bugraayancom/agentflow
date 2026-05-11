"""
AgentFlow - Yapılandırma Merkezi
Tüm sistem ayarları ve sabitler bu dosyada yönetilir.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Literal

from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    """Dil modeli yapılandırması."""
    provider: Literal["openai", "anthropic"] = "openai"
    model: str = "gpt-4o"
    temperature: float = 0.3
    max_tokens: int = 4096
    streaming: bool = True


@dataclass
class AgentConfig:
    """Ajan davranış parametreleri."""
    max_retries: int = 3
    max_revision_cycles: int = 3
    timeout_seconds: int = 120
    verbose: bool = True


@dataclass
class APIConfig:
    """FastAPI sunucu yapılandırması."""
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    cors_origins: list[str] = field(default_factory=lambda: ["*"])


@dataclass
class AppConfig:
    """Ana uygulama yapılandırması."""
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    tavily_api_key: str = field(default_factory=lambda: os.getenv("TAVILY_API_KEY", ""))
    llm: LLMConfig = field(default_factory=LLMConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    api: APIConfig = field(default_factory=APIConfig)

    def validate(self) -> None:
        """API anahtarlarının varlığını doğrular."""
        if not self.openai_api_key and not self.anthropic_api_key:
            raise EnvironmentError(
                "En az bir LLM sağlayıcı API anahtarı gerekli: "
                "OPENAI_API_KEY veya ANTHROPIC_API_KEY"
            )


# Tek global yapılandırma nesnesi
config = AppConfig()
