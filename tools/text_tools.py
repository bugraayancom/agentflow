"""
AgentFlow - Metin İşleme Araçları
Özet çıkarma ve anahtar nokta tespiti yardımcı fonksiyonları.
"""

from __future__ import annotations


def summarize_text(text: str, max_sentences: int = 5) -> str:
    """
    Uzun bir metni belirli cümle sayısına kısaltır.

    Args:
        text: Özetlenecek metin.
        max_sentences: Maksimum cümle sayısı.

    Returns:
        Kısaltılmış metin.
    """
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    selected = sentences[:max_sentences]
    return ". ".join(selected) + ("." if selected else "")


def extract_key_points(text: str) -> list[str]:
    """
    Metinden madde işaretli anahtar noktalar çıkarır.

    Args:
        text: İşlenecek metin.

    Returns:
        Anahtar nokta dizisi.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    key_points: list[str] = []

    for line in lines:
        cleaned = line.lstrip("-•*►▶→").strip()
        if cleaned and len(cleaned) > 20:
            key_points.append(cleaned)

    return key_points[:10]
