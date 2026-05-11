"""
AgentFlow - Paylaşılan Durum Tanımı
LangGraph üzerinden tüm ajanlar arasında aktarılan merkezi durum şeması.
"""

from __future__ import annotations

from typing import Annotated, TypedDict
import operator


class ResearchState(TypedDict):
    """
    Tüm ajanlar arasında akan merkezi durum nesnesi.

    LangGraph'ın reducer mekanizması sayesinde `messages` listesi
    her adımda üzerine yazılmak yerine birikimli olarak güncellenir.
    """

    # Kullanıcının orijinal araştırma sorusu
    query: str

    # Ajan mesaj geçmişi — operator.add ile birikmeli güncellenir
    messages: Annotated[list[dict], operator.add]

    # Planlayıcı ajanın ürettiği alt görev listesi
    plan: list[str]

    # Araştırmacı ajanın topladığı ham bulgular
    research_findings: list[str]

    # Analist ajanın ürettiği yapılandırılmış analiz
    analysis: str

    # Yazar ajanın ürettiği taslak rapor
    draft_report: str

    # Eleştirmen ajanın değerlendirmesi ve yönlendirme kararı
    critique: str

    # Eleştirmen tarafından verilen karar: "KABUL" veya "REVIZE"
    verdict: str

    # Kaç revizyon döngüsü tamamlandı
    revision_count: int

    # Son onaylanmış rapor
    final_report: str

    # Süreç boyunca oluşan hata mesajları
    errors: list[str]

    # İş akışının hangi aşamada olduğunu gösteren durum etiketi
    current_step: str
