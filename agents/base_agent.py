"""
AgentFlow - Temel Ajan Sınıfı
Tüm özelleşmiş ajanların miras aldığı soyut temel sınıf.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from rich.console import Console
from rich.panel import Panel

from agentflow.config import config
from agentflow.graph.state import ResearchState

console = Console()


class BaseAgent(ABC):
    """
    Tüm ajanların miras aldığı soyut temel sınıf.

    Her ajan:
    - Bir sistem rolü tanımlar (system_prompt)
    - `run()` metoduyla durumu alıp güncellenmiş durum döner
    - Hataları yakalar ve state.errors listesine ekler
    """

    name: str = "BaseAgent"
    role_color: str = "white"

    def __init__(self) -> None:
        self.llm = self._build_llm()

    def _build_llm(self) -> ChatOpenAI:
        """LLM istemcisini yapılandırır."""
        return ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            max_tokens=config.llm.max_tokens,
            api_key=config.openai_api_key or "sk-demo",  # type: ignore[arg-type]
        )

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """Ajanın kimliğini ve görevini tanımlayan sistem talimatı."""
        ...

    @abstractmethod
    def _execute(self, state: ResearchState) -> dict[str, Any]:
        """Ajan iş mantığını içeren soyut metot."""
        ...

    def run(self, state: ResearchState) -> dict[str, Any]:
        """
        Ajanı çalıştırır, hataları yakalar ve sonucu döner.
        LangGraph bu metodu düğüm işlevi olarak çağırır.
        """
        start = time.time()
        self._log_start(state)

        try:
            result = self._execute(state)
            elapsed = time.time() - start
            self._log_success(elapsed)
            return result
        except Exception as exc:
            elapsed = time.time() - start
            error_msg = f"[{self.name}] Hata ({elapsed:.1f}s): {exc}"
            console.print(f"[bold red]{error_msg}[/bold red]")
            return {
                "errors": [error_msg],
                "current_step": f"{self.name}_HATA",
            }

    def _chat(self, user_message: str) -> str:
        """LLM ile basit soru-cevap etkileşimi yapar."""
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message),
        ]
        response = self.llm.invoke(messages)
        return response.content if isinstance(response, AIMessage) else str(response.content)

    def _log_start(self, state: ResearchState) -> None:
        if config.agent.verbose:
            console.print(
                Panel(
                    f"[bold]Konu:[/bold] {state['query'][:80]}...",
                    title=f"[{self.role_color}] {self.name} başlıyor",
                    border_style=self.role_color,
                )
            )

    def _log_success(self, elapsed: float) -> None:
        if config.agent.verbose:
            console.print(
                f"[{self.role_color}]✓ {self.name} tamamlandı ({elapsed:.1f}s)[/{self.role_color}]"
            )
