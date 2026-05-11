"""
AgentFlow - Analist Ajan
Ham araştırma bulgularını yapılandırılmış analize dönüştürür.
"""

from __future__ import annotations

from typing import Any

from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState


class AnalyzerAgent(BaseAgent):
    """
    Araştırmacının bulgularını eleştirel bir gözle analiz eder.

    Girdisi: Ham araştırma bulguları listesi
    Çıktısı: Temaları, kalıpları ve içgörüleri vurgulayan yapılandırılmış analiz
    """

    name = "Analist"
    role_color = "yellow"

    @property
    def system_prompt(self) -> str:
        return """Sen stratejik bir düşünce analistisin. Görevin:
1. Araştırma bulgularını eleştirel biçimde değerlendirmek
2. Ortak temaları ve kalıpları tespit etmek
3. Çelişkili bilgileri belirlemek
4. Pratik içgörüler ve çıkarımlar üretmek

Analizini şu bölümlerle yapılandır:
- **Ana Temalar**: Tüm bulgularda tekrarlayan önemli konular
- **Kritik İçgörüler**: Beklenmedik veya önemli bulgular
- **Çelişkiler ve Boşluklar**: Eksik veya çelişen bilgiler
- **Pratik Çıkarımlar**: Gerçek dünyada ne anlama geldiği

Türkçe yaz, nesnel ol, kanıta dayalı argümanlar kur."""

    def _execute(self, state: ResearchState) -> dict[str, Any]:
        findings = state.get("research_findings", [])
        query = state["query"]

        combined = "\n\n---\n\n".join(findings)

        prompt = f"""Ana araştırma sorusu: {query}

Araştırma bulgularının tamamı:

{combined}

Bu bulgulara dayanarak kapsamlı bir analiz gerçekleştir.
Farklı kaynakların birbirini nasıl desteklediğini veya çeliştiğini göster.
Önemli kalıpları ve pratik çıkarımları vurgula."""

        analysis = self._chat(prompt)

        return {
            "analysis": analysis,
            "current_step": "YAZIM",
            "messages": [
                {
                    "role": "analyzer",
                    "content": "Analiz tamamlandı, yazım aşamasına geçiliyor",
                }
            ],
        }
