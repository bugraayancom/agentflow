"""
AgentFlow - Araştırmacı Ajan
Her alt görev için web araması yapar ve bulguları sentezler.
"""

from __future__ import annotations

from typing import Any

from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState
from agentflow.tools.search_tool import web_search


class ResearcherAgent(BaseAgent):
    """
    Planlayıcının ürettiği her alt görevi araştırır.

    Girdisi: Araştırma planı (alt görev listesi)
    Çıktısı: Her alt görev için ham araştırma bulguları
    """

    name = "Araştırmacı"
    role_color = "green"

    @property
    def system_prompt(self) -> str:
        return """Sen titiz bir araştırma uzmanısın. Görevin:
1. Verilen araştırma sorusunu analiz etmek
2. Arama sonuçlarından kritik bilgileri çıkarmak
3. Bulguları açık, organize ve kaynaklı biçimde sunmak

Kurallar:
- Yalnızca doğrulanabilir bilgileri dahil et
- Belirsizlikleri "kaynaklar bu konuda farklı görüşler sunmaktadır" şeklinde belirt
- Teknik terimleri kısaca açıkla
- Türkçe yaz"""

    def _execute(self, state: ResearchState) -> dict[str, Any]:
        plan = state.get("plan", [])
        query = state["query"]
        all_findings: list[str] = []

        for i, sub_task in enumerate(plan, 1):
            search_results = web_search(query=f"{query} {sub_task}", max_results=4)

            context = "\n\n".join(
                f"Kaynak {j}: {r['title']}\n{r['content']}"
                for j, r in enumerate(search_results, 1)
                if r.get("content")
            )

            prompt = f"""Araştırma sorusu: {sub_task}

Arama sonuçları:
{context}

Yukarıdaki kaynaklara dayanarak bu alt soruyu kapsamlı biçimde yanıtla.
Önemli istatistikleri, örnekleri ve uzman görüşlerini dahil et."""

            finding = self._chat(prompt)
            all_findings.append(f"## Alt Görev {i}: {sub_task}\n\n{finding}")

        return {
            "research_findings": all_findings,
            "current_step": "ANALIZ",
            "messages": [
                {
                    "role": "researcher",
                    "content": f"{len(all_findings)} alt görev araştırıldı",
                }
            ],
        }
