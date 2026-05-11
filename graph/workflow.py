"""
AgentFlow - LangGraph İş Akışı
Çok ajanlı araştırma sürecini yöneten durum makinesi.

Akış diyagramı:
  START
    │
    ▼
 [Planlayıcı] ──► Araştırma planı oluşturur
    │
    ▼
 [Araştırmacı] ──► Her alt görev için web araması + LLM sentezi
    │
    ▼
 [Analist] ──► Bulguları analiz eder, tema ve içgörü çıkarır
    │
    ▼
 [Yazar] ──► Profesyonel Markdown raporu taslağı oluşturur
    │
    ▼
 [Eleştirmen] ──► Raporu değerlendirir
    │
    ├── KABUL ──► [Sonuçlandır] ──► END
    │
    └── REVIZE ──► [Yazar] (maksimum 3 döngü)
"""

from __future__ import annotations

from typing import Literal

from langgraph.graph import END, START, StateGraph

from agentflow.agents.analyzer import AnalyzerAgent
from agentflow.agents.critic import CriticAgent
from agentflow.agents.planner import PlannerAgent
from agentflow.agents.researcher import ResearcherAgent
from agentflow.agents.writer import WriterAgent
from agentflow.graph.state import ResearchState

# Ajan örnekleri — her iş akışı için tek seferlik oluşturulur
_planner = PlannerAgent()
_researcher = ResearcherAgent()
_analyzer = AnalyzerAgent()
_writer = WriterAgent()
_critic = CriticAgent()

MAX_REVISIONS = 3


def _finalize(state: ResearchState) -> dict:
    """Onaylanan taslağı nihai rapora dönüştürür."""
    return {
        "final_report": state["draft_report"],
        "current_step": "TAMAMLANDI",
    }


def _route_after_critique(
    state: ResearchState,
) -> Literal["writer", "finalize"]:
    """
    Eleştirmenin kararına göre sonraki düğümü seçer.

    - "KABUL" veya maksimum revizyon limitine ulaşıldıysa → finalize
    - "REVIZE" → writer (yeniden yazım)
    """
    verdict = state.get("verdict", "REVIZE")
    revision_count = state.get("revision_count", 0)

    if verdict == "KABUL" or revision_count >= MAX_REVISIONS:
        return "finalize"
    return "writer"


def build_graph() -> StateGraph:
    """
    LangGraph durum makinesini oluşturur ve derler.

    Returns:
        Çalıştırılmaya hazır derlenmiş graf.
    """
    graph = StateGraph(ResearchState)

    # Düğümleri kaydet
    graph.add_node("planner", _planner.run)
    graph.add_node("researcher", _researcher.run)
    graph.add_node("analyzer", _analyzer.run)
    graph.add_node("writer", _writer.run)
    graph.add_node("critic", _critic.run)
    graph.add_node("finalize", _finalize)

    # Sabit kenarlar — doğrusal akış
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyzer")
    graph.add_edge("analyzer", "writer")
    graph.add_edge("writer", "critic")

    # Koşullu kenar — eleştirmenin kararına göre dal
    graph.add_conditional_edges(
        "critic",
        _route_after_critique,
        {
            "writer": "writer",
            "finalize": "finalize",
        },
    )

    graph.add_edge("finalize", END)

    return graph.compile()


# Modül düzeyinde tek derlenmiş graf örneği
compiled_graph = build_graph()
