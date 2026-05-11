# AgentFlow — Agentic AI Araştırma Sistemi

> **2026'nın En Büyük Yazılım Trendi:** Agentic AI (Özerk Çok Ajanlı Yapay Zeka)  
> **Framework:** LangGraph · **API:** FastAPI · **CLI:** Typer + Rich

---

## İçindekiler

1. [Proje Hakkında](#proje-hakkında)
2. [Neden Agentic AI?](#neden-agentic-ai)
3. [Mimari Yapı](#mimari-yapı)
4. [Ajan Rolleri](#ajan-rolleri)
5. [İş Akışı Diyagramı](#iş-akışı-diyagramı)
6. [Kurulum](#kurulum)
7. [Kullanım](#kullanım)
8. [API Referansı](#api-referansı)
9. [Yapılandırma](#yapılandırma)
10. [Proje Yapısı](#proje-yapısı)
11. [Geliştirici Notları](#geliştirici-notları)
12. [Kaynaklar ve Referanslar](#kaynaklar-ve-referanslar)

---

## Proje Hakkında

**AgentFlow**, kullanıcıdan aldığı karmaşık araştırma sorgusunu **beş özelleşmiş yapay zeka ajanına** bölerek kapsamlı, kaynaklandırılmış araştırma raporları üreten bir çok ajanlı sistemdir.

### Temel Özellikler

| Özellik | Açıklama |
|---------|----------|
| **Çok Ajanlı Orkestrasyon** | LangGraph ile yönlendirilen 5 ayrı ajan |
| **Eleştiri-Revizyon Döngüsü** | Raporlar maksimum 3 kez rafine edilir |
| **REST API** | FastAPI + Server-Sent Events akışı |
| **CLI Arayüzü** | Rich kütüphanesiyle zengin terminal çıktısı |
| **Demo Modu** | API anahtarı olmadan test edilebilir |
| **Çift LLM Desteği** | OpenAI veya Anthropic Claude |

---

## Neden Agentic AI?

### 2026'nın Teknoloji Trendi

**Agentic AI**, 2026 yılında yazılım endüstrisinin tartışmasız en büyük trendi olarak öne çıkmaktadır:

- **Gartner Ocak 2026 Raporu:** Kurumsal yazılım projelerinin **%40'ında** en az bir Agentic AI bileşeni bulunuyor
- **Capgemini Araştırması:** Agentic iş akışları yazılım geliştirme maliyetlerini **%35'e kadar** düşürüyor  
- **Pazar Büyüklüğü:** 2025-2030 arasında **%45 CAGR** ile büyümesi öngörülüyor

### Geleneksel AI ile Farkı

```
Geleneksel AI (Reaktif)          Agentic AI (Özerk)
─────────────────────            ──────────────────
Soru → Cevap                     Hedef → Plan → Yürütme → Değerlendirme
Tek adım                         Çok adımlı otonom görev
Sabit bağlam                     Dinamik durum yönetimi
İnsan her adımda dahil           Minimum insan müdahalesi
```

### Gerçek Dünya Kullanım Alanları

- **Kurumsal araştırma:** Pazar analizi, rekabetçi istihbarat
- **Yazılım geliştirme:** Kod üretimi, hata ayıklama, dokümantasyon
- **Hukuk & uyum:** Sözleşme analizi, mevzuat araştırması
- **Sağlık:** Klinik araştırma özetleri, tanı desteği
- **Finans:** Risk analizi, yatırım araştırması

---

## Mimari Yapı

AgentFlow, **Supervisor-Worker** paternini değiştirilmiş biçimde uygular:

```
┌─────────────────────────────────────────────────────────┐
│                    Kullanıcı Arayüzü                    │
│              CLI  ◄──────────►  REST API                │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                   LangGraph Durum Makinesi              │
│                                                         │
│   ResearchState (paylaşılan bellek)                     │
│   ┌─────────┬──────────┬──────────┬────────┬────────┐  │
│   │Planlayıcı│Araştırmacı│ Analist │  Yazar │Eleştirmn│  │
│   └─────────┴──────────┴──────────┴────────┴────────┘  │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                     Araç Katmanı                        │
│            Web Araması (Tavily) │ Metin İşleme         │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                      LLM Sağlayıcı                      │
│               OpenAI GPT-4o │ Anthropic Claude          │
└─────────────────────────────────────────────────────────┘
```

---

## Ajan Rolleri

### 1. Planlayıcı Ajan (`PlannerAgent`)

**Sorumluluk:** Kullanıcı sorgusunu 4-6 odaklı alt araştırma sorusuna böler.

**Girdisi:** Ham kullanıcı sorusu  
**Çıktısı:** JSON formatında araştırma planı

```
"Kuantum bilişim nedir?" sorusu için örnek plan:
1. Kuantum bilişimin temel prensipleri ve qübit yapısı
2. Mevcut kuantum bilgisayar donanımları ve üreticileri
3. Kuantum üstünlüğü — gerçek mi, abartı mı?
4. Endüstriyel uygulama alanları ve kısıtlamaları
5. Klasik bilgisayarlara karşı maliyet-fayda analizi
```

### 2. Araştırmacı Ajan (`ResearcherAgent`)

**Sorumluluk:** Her alt görev için web araması yapar ve sonuçları LLM ile sentezler.

**Girdisi:** Araştırma planı (alt görev listesi)  
**Çıktısı:** Her alt görev için ham araştırma bulguları  
**Araçlar:** `web_search()` (Tavily API veya demo modu)

### 3. Analist Ajan (`AnalyzerAgent`)

**Sorumluluk:** Tüm ham bulguları okuyarak ortak temalar, çelişkiler ve içgörüler çıkarır.

**Girdisi:** Ham araştırma bulguları listesi  
**Çıktısı:** Yapılandırılmış analiz metni  
**Çıktı bölümleri:** Ana Temalar, Kritik İçgörüler, Çelişkiler, Pratik Çıkarımlar

### 4. Yazar Ajan (`WriterAgent`)

**Sorumluluk:** Analiz çıktısından okunabilir, profesyonel bir Markdown raporu üretir.

**Girdisi:** Analiz metni + ham bulgular  
**Çıktısı:** Tam Markdown araştırma raporu  
**Rapor yapısı:** Yönetici Özeti → Giriş → Temel Bulgular → Analiz → Sonuç

### 5. Eleştirmen Ajan (`CriticAgent`)

**Sorumluluk:** Raporu kalite güvencesi açısından değerlendirir ve karar verir.

**Girdisi:** Taslak rapor  
**Çıktısı:** Değerlendirme + Karar (`KABUL` / `REVIZE`)  
**Döngü limiti:** Maksimum 3 revizyon

---

## İş Akışı Diyagramı

```
START
  │
  ▼
┌─────────────┐
│  Planlayıcı │  "Araştırma planı oluştur"
└──────┬──────┘
       │ 4-6 alt görev
       ▼
┌──────────────┐
│ Araştırmacı  │  "Her alt görev için web araştırması + sentez"
└──────┬───────┘
       │ Ham bulgular
       ▼
┌─────────────┐
│   Analist   │  "Tema tespiti ve içgörü çıkarımı"
└──────┬──────┘
       │ Yapılandırılmış analiz
       ▼
┌─────────────┐  ◄────────────────────────────────────┐
│    Yazar    │  "Markdown rapor oluştur"               │ REVIZE
└──────┬──────┘                                        │ (max 3×)
       │ Taslak rapor                                  │
       ▼                                               │
┌──────────────┐                                       │
│  Eleştirmen  │ ──── "Kalite yeterli değil" ──────────┘
└──────┬───────┘
       │ KABUL
       ▼
┌──────────────┐
│ Sonuçlandır  │  "Nihai raporu onayla"
└──────┬───────┘
       │
       ▼
      END
```

---

## Kurulum

### Gereksinimler

- Python **3.11** veya üzeri
- `pip` paket yöneticisi
- OpenAI veya Anthropic API anahtarı

### Adım 1 — Repoyu İndirin

```bash
git clone https://github.com/kullanici/agentflow.git
cd agentflow
```

### Adım 2 — Sanal Ortam Oluşturun

```bash
python -m venv .venv
source .venv/bin/activate      # macOS / Linux
# .venv\Scripts\activate       # Windows
```

### Adım 3 — Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

Paket olarak yüklemek için:

```bash
pip install -e .
```

### Adım 4 — Ortam Değişkenlerini Ayarlayın

```bash
cp .env.example .env
```

`.env` dosyasını düzenleyin:

```env
OPENAI_API_KEY=sk-...          # Zorunlu
TAVILY_API_KEY=tvly-...        # Opsiyonel (web araması için)
```

---

## Kullanım

### CLI — Araştırma Başlatma

```bash
# Temel kullanım
python main.py research "Büyük Dil Modellerinin endüstriyel güvenlik riskleri"

# Sonucu dosyaya kaydet
python main.py research "Kuantum kriptografi" --output rapor.md

# Sessiz mod (yalnızca nihai çıktı)
python main.py research "WebAssembly" --quiet

# İş akışı şeması
python main.py diagram
```

### API Sunucusu

```bash
# Sunucuyu başlat
python main.py serve

# Alternatif: uvicorn ile doğrudan
uvicorn agentflow.api.app:app --reload --port 8000
```

Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)

### API İstekleri

**Senkron araştırma:**

```bash
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"query": "Agentic AI nedir ve nasıl çalışır?"}'
```

**Streaming araştırma (SSE):**

```bash
curl -N http://localhost:8000/research/stream \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "Edge computing ve WebAssembly birleşimi"}'
```

**Python istemcisi:**

```python
import requests

response = requests.post(
    "http://localhost:8000/research",
    json={"query": "LangGraph ile çok ajanlı sistemler nasıl kurulur?"},
    timeout=180,
)

result = response.json()
print(result["final_report"])
print(f"Süre: {result['elapsed_seconds']}s")
print(f"Revizyon: {result['revision_count']}")
```

---

## API Referansı

### `POST /research`

Senkron araştırma çalıştırır. İş akışı tamamlanana kadar bekler.

**İstek gövdesi:**

```json
{
  "query": "Araştırılacak konu (10-500 karakter)"
}
```

**Başarılı yanıt (200):**

```json
{
  "query": "Orijinal soru",
  "final_report": "# Rapor Başlığı\n\n## Yönetici Özeti\n...",
  "plan": ["Alt görev 1", "Alt görev 2", "..."],
  "revision_count": 2,
  "elapsed_seconds": 87.4,
  "step_messages": [
    {"role": "planner", "content": "Plan oluşturuldu: 5 alt görev"},
    {"role": "researcher", "content": "5 alt görev araştırıldı"},
    {"role": "analyzer", "content": "Analiz tamamlandı"},
    {"role": "writer", "content": "Taslak oluşturuldu"},
    {"role": "critic", "content": "Karar: KABUL (Revizyon 2/3)"}
  ]
}
```

### `POST /research/stream`

Server-Sent Events ile adım adım çıktı akışı.

**SSE olayları:**

| Olay | Açıklama |
|------|----------|
| `start` | İş akışı başladı |
| `step` | Bir ajan adımı tamamlandı |
| `complete` | Tüm iş akışı bitti, nihai rapor hazır |
| `error` | Hata oluştu |

### `GET /health`

```json
{
  "status": "healthy",
  "model": "gpt-4o",
  "version": "1.0.0"
}
```

---

## Yapılandırma

`config.py` dosyasından tüm davranışlar özelleştirilebilir:

| Parametre | Varsayılan | Açıklama |
|-----------|-----------|----------|
| `LLM_MODEL` | `gpt-4o` | Kullanılacak model adı |
| `LLM_TEMPERATURE` | `0.3` | Yaratıcılık (0=deterministik, 1=çok yaratıcı) |
| `MAX_TOKENS` | `4096` | Tek LLM yanıtının maksimum token sayısı |
| `MAX_RETRIES` | `3` | Hata durumunda yeniden deneme sayısı |
| `MAX_REVISION_CYCLES` | `3` | Eleştirmen-yazar döngüsü maksimum sayısı |
| `TIMEOUT_SECONDS` | `120` | Ajan başına zaman aşımı |

---

## Proje Yapısı

```
agentflow/
├── agents/                    # Ajan sınıfları
│   ├── __init__.py
│   ├── base_agent.py          # Soyut temel sınıf
│   ├── planner.py             # Planlayıcı ajan
│   ├── researcher.py          # Araştırmacı ajan
│   ├── analyzer.py            # Analist ajan
│   ├── writer.py              # Yazar ajan
│   └── critic.py              # Eleştirmen ajan
│
├── graph/                     # LangGraph bileşenleri
│   ├── __init__.py
│   ├── state.py               # ResearchState TypedDict tanımı
│   └── workflow.py            # Graf yapısı ve yönlendirme mantığı
│
├── tools/                     # Araç fonksiyonları
│   ├── __init__.py
│   ├── search_tool.py         # Tavily / demo web araması
│   └── text_tools.py          # Metin özetleme ve analiz araçları
│
├── api/                       # FastAPI uygulaması
│   ├── __init__.py
│   └── app.py                 # Endpoint tanımları ve SSE akışı
│
├── main.py                    # CLI giriş noktası (Typer)
├── config.py                  # Merkezi yapılandırma
├── requirements.txt           # Python bağımlılıkları
├── pyproject.toml             # Paket meta verisi
├── .env.example               # Ortam değişkeni şablonu
└── README.md                  # Bu dosya
```

---

## Geliştirici Notları

### Yeni Ajan Ekleme

1. `agents/` klasörüne yeni dosya ekle
2. `BaseAgent`'i miras al, `system_prompt` ve `_execute` metodlarını implement et
3. `graph/workflow.py`'da yeni düğümü ve kenarları tanımla
4. `ResearchState`'e gerekli yeni alanları ekle

```python
# agents/fact_checker.py
from agentflow.agents.base_agent import BaseAgent
from agentflow.graph.state import ResearchState

class FactCheckerAgent(BaseAgent):
    name = "Doğrulama Uzmanı"
    role_color = "blue"

    @property
    def system_prompt(self) -> str:
        return "Sen bir doğrulama uzmanısın..."

    def _execute(self, state: ResearchState) -> dict:
        # İş mantığı
        ...
        return {"current_step": "DOGRULAMA", "messages": [...]}
```

### Yeni Araç Ekleme

```python
# tools/database_tool.py
def query_knowledge_base(query: str) -> list[dict]:
    """Bilgi tabanını sorgular."""
    ...
```

`ResearcherAgent`'ta import edip `_execute` içinde kullanabilirsiniz.

### LangGraph Checkpoint Kullanımı (İleri Düzey)

```python
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()
compiled_graph = build_graph().compile(checkpointer=checkpointer)

# Belirli bir thread ile çalıştır (devam ettirilebilir)
config = {"configurable": {"thread_id": "oturum-123"}}
result = compiled_graph.invoke(initial_state, config=config)
```

---

## Kaynaklar ve Referanslar

### Teknoloji Kaynakları

- [LangGraph Dokümantasyonu](https://langchain-ai.github.io/langgraph/) — Resmi rehber
- [LangGraph Multi-Agent Guide 2026](https://blogs.pavanrangani.com/multi-agent-ai-systems-langgraph-guide/) — Üretim kalıpları
- [Gartner Emerging Tech 2026](https://www.gartner.com/en/articles/top-technology-trends-2026) — Agentic AI trendleri
- [Tavily API](https://tavily.com) — Araştırma odaklı arama API'si
- [FastAPI Dokümantasyonu](https://fastapi.tiangolo.com) — REST API framework'ü

### Agentic AI Okuma Listesi

1. *"Agentic AI Nedir? 2026'nın En Büyük Yazılım Trendi"* — Alesta Web
2. *"LangGraph Multi-Agent Orchestration: Enterprise Playbook 2026"* — Gheware DevOps
3. *"Building Production Multi-Agent Systems"* — How2.sh
4. *"WebAssembly + AI Agents: The Next Convergence"* — Zylos Research

---

*Bu proje, 2026 yılının en büyük yazılım trendi olan Agentic AI'yı öğretmek ve
göstermek amacıyla eğitim amaçlı geliştirilmiştir.*

*AgentFlow, LangGraph'ın Supervisor-Worker paternini ve
eleştiri-revizyon döngüsü kalıbını örnek bir araştırma sistemi üzerinde uygular.*
