"""
AgentFlow - Yazar Ajan
Analiz bulgularını okunabilir, profesyonel bir rapora dönüştürür.
"""

from __future__ import annotations

from typing import Any

from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState


class WriterAgent(BaseAgent):
    """
    Analistin çıktısından yapılandırılmış bir araştırma raporu üretir.

    Girdisi: Yapılandırılmış analiz metni
    Çıktısı: Markdown formatında kapsamlı araştırma raporu
    """

    name = "Yazar"
    role_color = "magenta"

    @property
    def system_prompt(self) -> str:
        return """Sen profesyonel bir araştırma yazarısın. Görevin:
1. Araştırma bulgularını ve analizini akıcı bir rapora dönüştürmek
2. Geniş okuyucu kitlesine hitap eden açık dil kullanmak
3. Teknik içeriği anlaşılır ve ilgi çekici biçimde sunmak

Raporunu şu yapıda yaz:
# [Başlık]

## Yönetici Özeti
(3-4 cümle, en kritik bulguları özetle)

## Giriş
(Konunun bağlamını ve önemini açıkla)

## Temel Bulgular

### 1. [Tema başlığı]
...

### 2. [Tema başlığı]
...

## Analiz ve Değerlendirme
(Bulguların stratejik önemi)

## Sonuç ve Öneriler
(Önemli çıkarımlar, gelecek adımlar)

---
*Bu rapor AgentFlow Çok Ajanlı AI Sistemi tarafından oluşturulmuştur.*

Kurallar:
- Markdown başlıkları ve listeleri kullan
- Vurgu için **kalın** metin kullan
- Türkçe yaz
- Akademik ama erişilebilir ton kullan"""

    def _execute(self, state: ResearchState) -> dict[str, Any]:
        query = state["query"]
        analysis = state.get("analysis", "")
        findings = state.get("research_findings", [])

        findings_summary = "\n\n".join(findings[:3]) if findings else ""

        prompt = f"""Araştırma konusu: {query}

Araştırma bulguları özeti:
{findings_summary}

Analiz:
{analysis}

Yukarıdaki bilgilere dayanarak kapsamlı, profesyonel bir araştırma raporu yaz.
Raporun hem akademisyenlere hem de iş dünyası profesyonellerine hitap etmesini sağla."""

        draft = self._chat(prompt)

        return {
            "draft_report": draft,
            "current_step": "ELESTIRI",
            "messages": [
                {
                    "role": "writer",
                    "content": "Taslak rapor oluşturuldu, eleştiri aşamasına geçiliyor",
                }
            ],
        }
