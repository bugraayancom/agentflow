"""
AgentFlow - Eleştirmen Ajan
Taslak raporu kalite güvencesi açısından değerlendirir ve karar verir.
"""

from __future__ import annotations

from typing import Any

from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState


class CriticAgent(BaseAgent):
    """
    Yazar ajanın ürettiği raporu değerlendirir.

    Girdisi: Taslak rapor
    Çıktısı: Değerlendirme metni + "KABUL" veya "REVIZE" kararı

    Karar mantığı:
    - "KABUL" → rapor kalite standartlarını karşılıyor, final olarak işaretlenir
    - "REVIZE" → yazara geri gönderilir (max 3 döngü)
    """

    name = "Eleştirmen"
    role_color = "red"

    @property
    def system_prompt(self) -> str:
        return """Sen titiz bir araştırma editörüsün. Görevin:
1. Taslak raporu kapsamlılık, doğruluk ve netlik açısından değerlendirmek
2. Yapıcı geri bildirim vermek
3. Raporun yayınlanmaya hazır olup olmadığına karar vermek

Değerlendirmeni şu kriterlere göre yap:
- **Kapsam**: Tüm önemli konular ele alındı mı?
- **Netlik**: Okuyucunun anlayabileceği düzeyde mi?
- **Derinlik**: Yüzeysel mi yoksa gerçekten bilgi katıyor mu?
- **Yapı**: Mantıksal akış var mı?
- **Dil**: Türkçe doğru ve akıcı mı?

Yanıtını MUTLAKA şu formatta ver:

KARAR: KABUL veya KARAR: REVIZE

GERİ BİLDİRİM:
[Detaylı değerlendirme ve gerekirse revizyon önerileri]

Standartlar yüksek ama gereksiz mükemmeliyetçilikten kaçın.
Temel gereksinimler karşılanıyorsa KABUL ver."""

    def _execute(self, state: ResearchState) -> dict[str, Any]:
        draft = state.get("draft_report", "")
        query = state["query"]
        revision_count = state.get("revision_count", 0)

        prompt = f"""Araştırma sorusu: {query}

Taslak rapor (Revizyon #{revision_count + 1}):
{draft}

Bu raporu değerlendir. Revizyon sayısı {revision_count}/3 olduğunu unutma.
{
    "3. revizyona ulaşıldı, KABUL vermek için zorunlu olmadıkça REVIZE verme."
    if revision_count >= 2
    else ""
}"""

        response = self._chat(prompt)

        verdict = "KABUL" if "KARAR: KABUL" in response else "REVIZE"

        if revision_count >= state.get("max_revisions", 3):
            verdict = "KABUL"

        return {
            "critique": response,
            "verdict": verdict,
            "revision_count": revision_count + 1,
            "current_step": "TAMAMLANDI" if verdict == "KABUL" else "REVIZYON",
            "messages": [
                {
                    "role": "critic",
                    "content": f"Karar: {verdict} (Revizyon {revision_count + 1}/3)",
                }
            ],
        }
