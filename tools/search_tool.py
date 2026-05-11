"""
AgentFlow - Web Arama Aracı
Tavily API üzerinden gerçek zamanlı web araması yapar.
API anahtarı yoksa simüle edilmiş sonuçlar döner (demo modu).
"""

from __future__ import annotations

import os
from typing import Any


def web_search(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """
    Verilen sorgu için web araması gerçekleştirir.

    Args:
        query: Aranacak konu veya soru.
        max_results: Döndürülecek maksimum sonuç sayısı.

    Returns:
        Her biri `title`, `url`, `content` anahtarları içeren sonuç listesi.
    """
    tavily_key = os.getenv("TAVILY_API_KEY", "")

    if tavily_key:
        return _tavily_search(query, tavily_key, max_results)

    return _demo_search(query, max_results)


def _tavily_search(query: str, api_key: str, max_results: int) -> list[dict[str, str]]:
    """Tavily API ile gerçek arama yapar."""
    try:
        from tavily import TavilyClient  # type: ignore[import-untyped]

        client = TavilyClient(api_key=api_key)
        response: Any = client.search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
        )
        return [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", ""),
            }
            for r in response.get("results", [])
        ]
    except Exception as exc:
        return [{"title": "Hata", "url": "", "content": f"Arama başarısız: {exc}"}]


def _demo_search(query: str, max_results: int) -> list[dict[str, str]]:
    """
    API anahtarı olmadan çalışan demo modu.
    Gerçekçi araştırma çıktısı simüle eder.
    """
    return [
        {
            "title": f"[Demo] {query} - Kapsamlı Analiz Raporu",
            "url": "https://example.com/demo-research",
            "content": (
                f"'{query}' konusuna ilişkin demo araştırma sonucu. "
                "Bu içerik, TAVILY_API_KEY ortam değişkeni tanımlı olmadığı için "
                "simüle edilmektedir. Gerçek aramalar için .env dosyanıza "
                "Tavily API anahtarınızı ekleyin."
            ),
        }
        for _ in range(min(max_results, 3))
    ]
