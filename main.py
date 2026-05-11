"""
AgentFlow - Ana Giriş Noktası

Kullanım:
  CLI araştırma modu:
    python main.py research "Agentic AI nedir?"

  API sunucusu başlatma:
    python main.py serve

  Görsel iş akışı şeması:
    python main.py diagram
"""

from __future__ import annotations

import sys
import time

import typer
import uvicorn
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule

from agentflow.config import config
from agentflow.graph.workflow import compiled_graph

app = typer.Typer(
    name="agentflow",
    help="AgentFlow — Agentic AI Araştırma Sistemi",
    add_completion=False,
)
console = Console()


@app.command("research")
def research(
    query: str = typer.Argument(..., help="Araştırılacak konu veya soru"),
    output_file: str = typer.Option(
        None, "--output", "-o", help="Sonucu kaydetmek için dosya yolu (.md)"
    ),
    verbose: bool = typer.Option(True, "--verbose/--quiet", help="Ayrıntılı çıktı"),
) -> None:
    """
    Verilen konu için tam araştırma iş akışını çalıştırır.

    Örnek:
      python main.py research "Kuantum bilişimin endüstriyel uygulamaları"
    """
    config.agent.verbose = verbose

    console.print(
        Panel.fit(
            f"[bold cyan]Araştırma başlıyor...[/bold cyan]\n[white]{query}[/white]",
            title="[bold]AgentFlow[/bold]",
            border_style="cyan",
        )
    )

    initial_state = {
        "query": query,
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

    start_time = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("İş akışı çalışıyor...", total=None)

        try:
            for step_name, step_state in compiled_graph.stream(initial_state):
                step_label = step_state.get("current_step", step_name)
                progress.update(task, description=f"[cyan]{step_name}[/cyan] → {step_label}")

            final_state = step_state

        except Exception as exc:
            console.print(f"\n[bold red]Hata: {exc}[/bold red]")
            raise typer.Exit(code=1) from exc

    elapsed = time.time() - start_time
    final_report = final_state.get("final_report", "Rapor üretilemedi.")

    console.print(Rule("[bold green]ARAŞTIRMA TAMAMLANDI[/bold green]"))
    console.print(
        f"[dim]Süre: {elapsed:.1f}s | "
        f"Revizyon: {final_state.get('revision_count', 0)} | "
        f"Alt görev: {len(final_state.get('plan', []))}[/dim]\n"
    )
    console.print(Markdown(final_report))

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(final_report)
        console.print(f"\n[green]✓ Rapor kaydedildi:[/green] {output_file}")

    if final_state.get("errors"):
        console.print("\n[yellow]Uyarılar:[/yellow]")
        for err in final_state["errors"]:
            console.print(f"  [yellow]• {err}[/yellow]")


@app.command("serve")
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Sunucu adresi"),
    port: int = typer.Option(8000, "--port", "-p", help="Port numarası"),
    reload: bool = typer.Option(False, "--reload", help="Otomatik yeniden yükleme"),
) -> None:
    """
    FastAPI REST API sunucusunu başlatır.

    Swagger UI: http://localhost:8000/docs
    """
    console.print(
        Panel.fit(
            f"[bold green]API Sunucusu Başlıyor[/bold green]\n"
            f"[white]http://{host}:{port}[/white]\n"
            f"[dim]Swagger UI: http://localhost:{port}/docs[/dim]",
            border_style="green",
        )
    )
    uvicorn.run(
        "agentflow.api.app:app",
        host=host,
        port=port,
        reload=reload,
    )


@app.command("diagram")
def diagram() -> None:
    """İş akışı diyagramını ASCII olarak görüntüler."""
    chart = """
    ┌─────────────────────────────────────────────────────────────┐
    │              AgentFlow İş Akışı Diyagramı                   │
    └─────────────────────────────────────────────────────────────┘

         START
           │
           ▼
    ┌─────────────┐
    │  Planlayıcı │  ← Kullanıcı sorgusunu 4-6 alt göreve böler
    └──────┬──────┘
           │ Plan
           ▼
    ┌──────────────┐
    │ Araştırmacı  │  ← Her alt görev için web araması + LLM sentezi
    └──────┬───────┘
           │ Bulgular
           ▼
    ┌─────────────┐
    │   Analist   │  ← Tema tespiti, içgörü çıkarımı, sentez
    └──────┬──────┘
           │ Analiz
           ▼
    ┌─────────────┐   ◄─────────────────────────────────┐
    │    Yazar    │  ← Markdown rapor taslağı oluşturur  │ REVİZE
    └──────┬──────┘                                      │
           │ Taslak                                      │
           ▼                                             │
    ┌──────────────┐                                     │
    │  Eleştirmen  │  ← Kalite değerlendirmesi            │
    └──────┬───────┘                                     │
           │                                             │
        KABUL ──────────────────────────────────────────►│
           │                                             │
           ▼                                        (max 3 döngü)
    ┌──────────────┐
    │ Sonuçlandır  │  ← Nihai raporu onaylar
    └──────┬───────┘
           │
           ▼
          END
    """
    console.print(Panel(chart, title="[cyan]AgentFlow[/cyan]", border_style="cyan"))


def main() -> None:
    """Ana giriş fonksiyonu."""
    if len(sys.argv) == 1:
        console.print(
            Panel.fit(
                "[bold cyan]AgentFlow[/bold cyan] — Agentic AI Araştırma Sistemi\n\n"
                "Komutlar:\n"
                "  [green]research[/green]  Araştırma başlat\n"
                "  [green]serve[/green]     API sunucusu başlat\n"
                "  [green]diagram[/green]   İş akışı şemasını göster\n\n"
                "[dim]Yardım için: python main.py --help[/dim]",
                border_style="cyan",
            )
        )
    app()


if __name__ == "__main__":
    main()
