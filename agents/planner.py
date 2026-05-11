"""
AgentFlow - Planlayıcı Ajan
Kullanıcı sorgusunu analiz eder ve araştırma alt görevlerine böler.
"""

from __future__ import annotations

import json
from typing import Any

from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState


class PlannerAgent(BaseAgent):
    """
    Araştırma sorgusunu yapılandırılmış bir plana dönüştürür.

    Girdisi: Kullanıcının araştırma sorusu
    Çıktısı: Araştırmacı ajanın takip edeceği alt görev listesi
    """

    name = "Planlayıcı"
    role_color = "cyan"

    @property
    def system_prompt(self) -> str:
        return """Sen deneyimli bir araştırma mimarısın. Görevin:
1. Kullanıcının araştırma sorgusunu analiz etmek
2. Konuyu 4-6 odaklı alt araştırma sorusuna bölmek
3. Her alt sorunun farklı bir boyutu kapsamasını sağlamak

Çıktını MUTLAKA şu JSON formatında ver:
{
  "plan": [
    "Alt soru 1: ...",
    "Alt soru 2: ...",
    "Alt soru 3: ...",
    "Alt soru 4: ...",
    "Alt soru 5: ..."
  ]
}

Kurallar:
- Her alt soru bağımsız olarak araştırılabilir olmalı
- Sorular birbirini tamamlamalı, tekrarlamamalı
- Türkçe yaz
- JSON dışında hiçbir şey yazma"""

    def _execute(self, state: ResearchState) -> dict[str, Any]:
        prompt = f"""Araştırma sorusu: {state['query']}

Bu konuyu kapsamlı biçimde araştırmak için alt görev planı oluştur."""

        raw_response = self._chat(prompt)

        try:
            start_idx = raw_response.find("{")
            end_idx = raw_response.rfind("}") + 1
            json_str = raw_response[start_idx:end_idx]
            data = json.loads(json_str)
            plan: list[str] = data.get("plan", [])
        except (json.JSONDecodeError, ValueError):
            plan = [
                f"1. {state['query']} konusunun temel kavramları nelerdir?",
                f"2. {state['query']} alanındaki güncel gelişmeler nelerdir?",
                f"3. {state['query']} konusunun pratik uygulamaları nelerdir?",
                f"4. {state['query']} ile ilgili zorluklar ve çözümler nelerdir?",
                f"5. {state['query']} alanının geleceği nasıl şekillenecek?",
            ]

        return {
            "plan": plan,
            "current_step": "ARASTIRMA",
            "messages": [
                {
                    "role": "planner",
                    "content": f"Plan oluşturuldu: {len(plan)} alt görev",
                }
            ],
        }
