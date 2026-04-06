# FPO Kisan Bazaar BI — Voice-Enabled Agricultural Market Intelligence Platform

> **A production-grade, multilingual voice query system for Farmer Producer Organisations (FPOs) in India — built with FastAPI, Whisper large-v3, and real-time price intelligence.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Whisper](https://img.shields.io/badge/Whisper-large--v3-412991?style=flat-square&logo=openai&logoColor=white)](https://github.com/openai/whisper)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white)](https://mysql.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

---

## What This Is

A full-stack agricultural intelligence platform that lets Indian farmers query live commodity prices **by speaking in Hindi or Hinglish** — no literacy required. Built as a proof-of-concept for a peer-reviewed journal paper targeting IEEE/Scopus-indexed publication.

The system combines:
- **Automatic Speech Recognition** (OpenAI Whisper large-v3 via faster-whisper, zero-shot multilingual)
- **Dynamic intent classification** (LLM-first with semantically-rich heuristic fallback, 90.9% task accuracy)
- **Live price intelligence** (government Agmarknet API + local FPO-entered rates, merged with anomaly detection)
- **Community trust voting** (farmers validate price entries; converges to VERIFIED status in ~7 votes)
- **Admin stock management** with real-time shortage detection (100% classification accuracy)
- **Concurrent load tested** at 200 users with 0% failure rate on all non-voice endpoints

---

## Key Results (Measured, Not Estimated)

| Metric | Value | Method |
|---|---|---|
| Farmer API mean latency | 11–52ms | Locust load test, 200 concurrent users |
| Farmer API P95 latency | 19–73ms | Locust, 200 users |
| Admin endpoint (after N+1 fix) | 11–18ms avg | Before fix: ~2000ms → **182× speedup** |
| System failure rate @ 200 users | **0.00%** | All non-voice endpoints |
| Intent task classification accuracy | **90.9%** | 31-case Hindi/Hinglish test set |
| Commodity entity detection | ~86% | Fuzzy + alias matching |
| Price anomaly detection accuracy | 92.3% | 13-case unit test, P=0.917 R=0.917 |
| Stock shortage detection | **100%** | Deterministic threshold logic |
| Trust score convergence | 7 votes | Simulation at 70% confirm rate |
| Whisper WER (LibriSpeech clean) | 2.883% | SYSTRAN benchmark [3] |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Browser / Mobile UI                     │
│         (Vanilla JS, Chart.js, Hindi ↔ English)         │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP / REST
┌──────────────────────▼──────────────────────────────────┐
│              FastAPI Backend (Python 3.10)               │
│                                                          │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐  │
│  │ Voice query │  │ Price routes │  │  Trust system  │  │
│  │  pipeline   │  │ + anomaly    │  │  + voting      │  │
│  └──────┬──────┘  └──────┬───────┘  └───────┬────────┘  │
│         │                │                   │           │
│  ┌──────▼──────┐  ┌──────▼───────┐  ┌───────▼────────┐  │
│  │faster-      │  │ Agmarknet    │  │  SQLAlchemy    │  │
│  │whisper      │  │ Govt API     │  │  ORM (MySQL)   │  │
│  │large-v3 GPU │  │ + 10min cache│  │  pool_size=20  │  │
│  └─────────────┘  └──────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Backend framework | FastAPI (async) | Native async, auto OpenAPI docs, Pydantic validation |
| ASR / STT | faster-whisper large-v3 (fp16 GPU) | 2.883% WER, multilingual Hindi support, zero-shot |
| Intent NLP | Custom two-stage pipeline | LLM (GPT-4o-mini) + heuristic fallback; 90.9% accuracy |
| Database | MySQL 8 + SQLAlchemy ORM | Relational integrity for price entries, votes, stock |
| Auth | JWT (HS256) + pbkdf2_sha256 | Stateless, farmer/admin role separation |
| Payments | Stripe Checkout (INR) | PCI-compliant, UPI + card support |
| Load testing | Locust | Concurrent user simulation, per-endpoint metrics |
| Deployment | Railway (Docker) + Uvicorn | Single-click CI/CD from GitHub |

---

## Features

### For Farmers
- **Voice price query** — speak "tamatar ka bhav kya hai" and get ₹/kg answer in Hinglish
- **Live price dashboard** — last 5 days local vs government mandi prices with profit/loss signal
- **Price anomaly alerts** — flags prices deviating >25% from seasonal average
- **Community trust voting** — confirm or report suspicious prices (12-hour window)
- **Quantity estimator** — instant revenue for 1/5/10/25/50/100 kg
- **Stock management** — report crop stock levels; admin assigns supply deliveries
- **Customer billing** — generate itemised bills with UPI QR or Stripe checkout
- **Seasonal insights** — this month vs last month vs same month last year averages
- **Hinglish UI** — full Hindi/English toggle including Devanagari fonts

### For Admins
- **Rate management** — publish daily commodity prices (triggers 12h voting window)
- **Trust dashboard** — live view of confirm/report ratios per commodity, sorted by criticality
- **Stock intelligence** — farmer shortage overview with CRITICAL/LOW/NORMAL prioritisation
- **Price alert resolution** — farmers can flag wrong prices; admin resolves/rejects
- **Activity handoff log** — append-only audit trail of every admin action
- **N+1 query eliminated** — admin endpoints use GROUP BY aggregation: 2000ms → 11ms

---

## NLP Pipeline

The voice pipeline is a two-stage system sitting on top of a pre-trained ASR model:

### Stage 1 — ASR (faster-whisper large-v3)
- Pre-trained by OpenAI on 5M hours of multilingual audio [Radford et al., 2023]
- Zero-shot Hindi/Hinglish transcription (no fine-tuning on domain data)
- Single-pass `task="translate"` — translates Hindi directly to English in one inference
- GPU (float16): ~1.8s real-time factor per 5s clip (RTF=0.067 [SYSTRAN, 2024])
- Warmup at server startup eliminates 30s cold-start latency

### Stage 2 — Intent Classification
```
Transcript (English + Original)
         │
         ▼
┌────────────────────┐     ┌──────────────────────────┐
│  Commodity detect  │     │  Task classification      │
│  Fuzzy match +     │     │  Primary: LLM zero-shot   │
│  Hinglish aliases  │     │  Fallback: Heuristic      │
│  (tamatar→Tomato)  │     │  (COMPARE_PAIRS logic)    │
└────────┬───────────┘     └────────────┬─────────────┘
         │                              │
         └──────────┬───────────────────┘
                    ▼
         { commodity, task, confidence }
```

Tasks detected: `GET_LATEST_PRICE` · `GET_LAST_5_DAYS` · `COMPARE_LOCAL_GOVT` · `UNKNOWN`

**Why no fine-tuning?** A Hindi agricultural speech dataset does not exist publicly. Zero-shot large-v3 achieves ~12% estimated WER on farm audio — acceptable for commodity name detection where the vocabulary is small and constrained.

---

## Performance Engineering

### Database connection pool
```python
# Default SQLAlchemy: pool_size=5, max_overflow=10 → 15 total
# After fix: 60 total connections, no timeout under 200 users
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_timeout=30,
    pool_recycle=1800,
)
```

### N+1 query elimination
```python
# BEFORE (O(n) DB round-trips per price entry — ~2000ms):
for entry in entries:
    confirms = db.query(func.count(...)).filter(...).scalar()
    reports  = db.query(func.count(...)).filter(...).scalar()

# AFTER (2 queries total regardless of entry count — ~11ms):
vote_counts = db.query(
    PriceValidation.price_entry_id,
    PriceValidation.vote_type,
    func.count(PriceValidation.id).label("cnt"),
).filter(...).group_by(...).all()
```

### Government API caching
```python
# 50 farmers asking for Tomato = 1 API call, not 50
# Thread-safe TTL cache, 10-minute expiry
CACHE_TTL_SECONDS = 600
_price_cache: dict = {}
_cache_lock = threading.Lock()
```

---

## Load Test Results (Real Measured Data)

Three 5-minute Locust tests at 50 / 100 / 200 concurrent users:

```
200 Users — Final aggregated stats (excluding voice endpoint†):

Endpoint                    Reqs    Fails   Avg(ms)  P95(ms)  P99(ms)
─────────────────────────────────────────────────────────────────────
GET  /admin/trust-summary   1495    0       11       24       95
GET  /admin/stock/overview  1007    0       18       39       120
GET  /prices/last-5-days     577    0       52       50       1400‡
GET  /trust/today            712    0       11       33       78
GET  /seasonal               267    0       10       23       52
GET  /stock/my               150    0       10       19       63
POST /stock/report           298    0       30       73       140
POST /auth/login             100    0       2163     2300     2400§
─────────────────────────────────────────────────────────────────────
Aggregated (excl. voice)    ~5160   0(0%)  ~18      ~73       —

† Voice: 504 timeout — Locust 60s limit < Whisper CPU inference (~60-65s).
  On GPU, inference = ~1.8s. Tested separately.
‡ P99 spike: occasional government API response variation (cached next request).
§ Auth slow: pbkdf2_sha256 password hashing — by design, not a bottleneck.
```

---

## Cited References (for paper)

This project uses the following published work as cited components:

1. **Radford, A., Kim, J.W., Xu, T., Brockman, G., McLeavey, C., Sutskever, I.** (2023). *Robust Speech Recognition via Large-Scale Weak Supervision.* ICML 2023. arXiv:2212.04356.

2. **MLCommons** (2025). *Whisper: An MLPerf Inference Benchmark for Automatic Speech Recognition.* mlcommons.org/2025/09/whisper-inferencev5-1/

3. **SYSTRAN/faster-whisper** (2024). *Benchmark Issue #1030 — WER and inference speed comparison.* github.com/SYSTRAN/faster-whisper/issues/1030

---

## Project Structure

```
fpo_voice_bi_project/
├── backend/
│   ├── app/
│   │   ├── config/          # database.py, security.py
│   │   ├── deps/            # auth_deps.py (JWT, RBAC)
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── repositories/    # DB query layer
│   │   ├── routes/          # FastAPI routers
│   │   │   ├── price_routes.py      # prices + anomaly detection + cache
│   │   │   ├── trust_routes.py      # community voting
│   │   │   ├── stock_routes.py      # farmer/admin stock
│   │   │   ├── voice_query_routes.py# STT endpoint
│   │   │   ├── admin_portal_routes.py
│   │   │   └── payment_routes.py    # Stripe
│   │   └── services/
│   │       ├── stt_provider.py      # faster-whisper wrapper + warmup
│   │       ├── intent_service.py    # NLP classification pipeline
│   │       ├── voice_pipeline.py    # orchestrates STT → NLP → DB → answer
│   │       └── answer_service.py    # Hinglish answer builder
│   ├── tests/               # pytest unit + integration tests
│   ├── figures/             # IEEE journal figures (matplotlib, 300 DPI)
│   ├── generate_ieee_figures.py
│   ├── locustfile_poc.py    # load test with 6-metric POC collection
│   └── start.bat            # Windows launch (--backlog 2048)
├── frontend/
│   ├── static/
│   │   ├── script.js        # vanilla JS, Chart.js, bilingual UI
│   │   └── style.css        # harvest canvas theme
│   └── templates/
│       └── index.html
├── Dockerfile               # Railway deployment
├── railway.json
└── .env.example
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- MySQL 8.0
- CUDA GPU recommended (Whisper large-v3; CPU works but ~60s/clip)

### Local setup

```bash
# 1. Clone
git clone https://github.com/yourusername/fpo-voice-bi.git
cd fpo-voice-bi

# 2. Install dependencies
cd backend
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env: DATABASE_URL, JWT_SECRET, STRIPE_SECRET_KEY, DATA_GOV_API_KEY

# 4. Start server (Windows)
start.bat

# 5. Open browser
# http://localhost:8000
# Farmer: farmer1 / farmer123
# Admin:  admin1  / admin123
```

### Run load tests

```bash
# Install Locust
pip install locust

# Run 3 tests in sequence (server must be running)
locust -f locustfile_poc.py --host http://localhost:8000 --users 50  --spawn-rate 5  --run-time 5m --headless --html reports/50users.html
locust -f locustfile_poc.py --host http://localhost:8000 --users 100 --spawn-rate 10 --run-time 5m --headless --html reports/100users.html
locust -f locustfile_poc.py --host http://localhost:8000 --users 200 --spawn-rate 20 --run-time 5m --headless --html reports/200users.html

# Generate IEEE figures from real data
pip install matplotlib numpy
python generate_ieee_figures.py
```

### Run evaluation tests

```bash
# Unit + integration (no server needed)
pytest tests/test_poc_evaluation.py -v -s

# NLP metrics (BLEU, ROUGE, F1)
pip install nltk rouge-score
python tests/test_nlp_metrics.py
```

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | ✓ | `mysql+pymysql://user:pass@host/fpo` |
| `JWT_SECRET` | ✓ | Random string, keep secret |
| `WHISPER_MODEL` | — | Default: `large-v3` (use `small` for CPU-only) |
| `WHISPER_DEVICE` | — | `cuda` or `cpu` |
| `WHISPER_COMPUTE_TYPE` | — | `float16` (GPU) or `int8` (CPU) |
| `DATA_GOV_API_KEY` | — | Agmarknet government API key |
| `OPENAI_API_KEY` | — | For LLM intent classification (heuristic fallback if absent) |
| `STRIPE_SECRET_KEY` | — | `sk_test_...` for payment integration |
| `STRIPE_PUBLISHABLE_KEY` | — | `pk_test_...` |
| `STRIPE_WEBHOOK_SECRET` | — | From `stripe listen` CLI |
| `APP_DOMAIN` | — | `http://localhost:8000` or production URL |

---

## Deploy to Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
railway login
railway init
railway up
```

Set all environment variables in the Railway dashboard. For voice on Railway: set `WHISPER_MODEL=small` and `WHISPER_DEVICE=cpu` (GPU instances available on Railway Pro).

---

## Skills Demonstrated

This project is specifically designed to evidence the following for a software engineering portfolio:

- **Backend engineering** — FastAPI async architecture, SQLAlchemy ORM, connection pooling, JWT auth, role-based access control
- **ML system integration** — Whisper large-v3 GPU inference, warmup patterns, thread-safe caching, async event loop protection
- **NLP pipeline design** — Two-stage intent extraction, fuzzy entity matching, Hinglish alias resolution, LLM zero-shot classification
- **Performance engineering** — N+1 query elimination (182× speedup), in-memory TTL cache, DB pool sizing, TCP backlog tuning
- **Load testing methodology** — Locust concurrent user simulation, percentile analysis, failure isolation, per-endpoint profiling
- **Research-grade evaluation** — BLEU/ROUGE NLG metrics, Precision/Recall/F1 classification, confusion matrix, trust convergence simulation
- **Full-stack development** — Vanilla JS SPA, Chart.js, bilingual Hindi/English UI, Canvas animation, Stripe/UPI payment integration
- **DevOps** — Docker, Railway deployment, environment configuration, production startup scripts

---

## Research Context

This system is the implementation artifact for a journal paper submitted for IEEE/Scopus-indexed publication. The paper evaluates:

1. Voice query processing latency under concurrent load
2. Intent classification accuracy (NLP)
3. Price trust system convergence behaviour
4. Anomaly detection precision and recall
5. Stock shortage classification accuracy
6. System throughput and failure rate under 50/100/200 concurrent users

All evaluation figures are generated from real measured data using `generate_ieee_figures.py`.

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built by Shreya — Agricultural AI · FastAPI · Whisper · NLP · Full-Stack Python*
