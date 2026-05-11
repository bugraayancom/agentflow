"""
AgentFlow - FastAPI REST API
Çok ajanlı araştırma sistemine HTTP arayüzü sağlar.

Endpoint'ler:
  POST /research      → Yeni araştırma başlatır (blocking)
  POST /research/stream → Server-Sent Events ile canlı akış
  GET  /health        → Sistem durumu kontrolü
  GET  /docs          → Swagger UI (otomatik)
"""

from __future__ import annotations

import asyncio
import json
import time
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from agentflow.config import config
from agentflow.graph.workflow import compiled_graph

app = FastAPI(
    title="AgentFlow API",
    description=(
        "Agentic AI tabanlı araştırma sistemi. "
        "Planlayıcı → Araştırmacı → Analist → Yazar → Eleştirmen "
        "iş akışıyla kapsamlı araştırma raporları üretir."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Şemalar ──────────────────────────────────────────────────────────────────

class ResearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=10,
        max_length=500,
        example="Agentic AI'nın 2026'daki kurumsal uygulamaları nelerdir?",
        description="Araştırılacak konu veya soru",
    )


class ResearchResponse(BaseModel):
    query: str
    final_report: str
    plan: list[str]
    revision_count: int
    elapsed_seconds: float
    step_messages: list[dict]


class HealthResponse(BaseModel):
    status: str
    model: str
    version: str


# ── Endpoint'ler ─────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["Sistem"])
async def health_check() -> HealthResponse:
    """Sistem durumunu ve yapılandırmayı döner."""
    return HealthResponse(
        status="healthy",
        model=config.llm.model,
        version="1.0.0",
    )


@app.post("/research", response_model=ResearchResponse, tags=["Araştırma"])
async def run_research(request: ResearchRequest) -> ResearchResponse:
    """
    Senkron araştırma çalıştırır ve tamamlandığında tam raporu döner.

    Uzun sürebilir (30–120 saniye). Gerçek zamanlı takip için
    `/research/stream` endpoint'ini kullanın.
    """
    start_time = time.time()

    initial_state = {
        "query": request.query,
        "messages": [],
        "plan": [],
        "research_findings": [],
        "analysis": "",
        "draft_report": "",
        "critique": "",
        "verdict": "",
        "revision_count": 0,
        "final_report": "",
        "errors": [],
        "current_step": "BASLANGIC",
    }

    try:
        final_state = await asyncio.to_thread(
            compiled_graph.invoke, initial_state
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"İş akışı hatası: {exc}",
        ) from exc

    elapsed = round(time.time() - start_time, 2)

    return ResearchResponse(
        query=request.query,
        final_report=final_state.get("final_report", "Rapor üretilemedi."),
        plan=final_state.get("plan", []),
        revision_count=final_state.get("revision_count", 0),
        elapsed_seconds=elapsed,
        step_messages=final_state.get("messages", []),
    )


@app.post("/research/stream", tags=["Araştırma"])
async def stream_research(request: ResearchRequest) -> StreamingResponse:
    """
    Server-Sent Events üzerinden iş akışı adımlarını canlı olarak akıtır.

    Her SSE mesajı bir ajan adımının tamamlandığını bildirir.
    Son `event: complete` mesajı nihai raporu içerir.
    """

    async def event_generator() -> AsyncGenerator[str, None]:
        initial_state = {
            "query": request.query,
            "messages": [],
            "plan": [],
            "research_findings": [],
            "analysis": "",
            "draft_report": "",
            "critique": "",
            "verdict": "",
            "revision_count": 0,
            "final_report": "",
            "errors": [],
            "current_step": "BASLANGIC",
        }

        yield _sse_event("start", {"message": f"Araştırma başlıyor: {request.query}"})

        try:
            async for step_name, step_state in _stream_graph(initial_state):
                payload = {
                    "step": step_name,
                    "current_step": step_state.get("current_step", ""),
                    "messages": step_state.get("messages", []),
                }
                yield _sse_event("step", payload)

            yield _sse_event(
                "complete",
                {
                    "final_report": step_state.get("final_report", ""),
                    "plan": step_state.get("plan", []),
                    "revision_count": step_state.get("revision_count", 0),
                },
            )
        except Exception as exc:
            yield _sse_event("error", {"detail": str(exc)})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


async def _stream_graph(initial_state: dict):
    """LangGraph'ın stream metodunu async üretecine sarar."""
    loop = asyncio.get_event_loop()

    def _sync_stream():
        return list(compiled_graph.stream(initial_state))

    steps = await loop.run_in_executor(None, _sync_stream)
    for step_name, step_state in steps:
        yield step_name, step_state


def _sse_event(event: str, data: dict) -> str:
    """SSE formatında metin döner."""
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
