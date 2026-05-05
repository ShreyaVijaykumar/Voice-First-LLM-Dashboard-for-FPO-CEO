# FPO Kisan Bazaar

**A voice-enabled agricultural market intelligence platform for rural Indian farmers.**

FPO Kisan Bazaar allows farmers and FPO (Farmer Producer Organisation) agents to query live commodity prices in Hindi, Hinglish, or English — by speaking or typing — and receive instant, localised market intelligence. Admins manage local mandi rates, resolve price disputes, and monitor farmer stock levels through a dedicated portal.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Features](#2-features)
3. [Architecture](#3-architecture)
4. [Project Structure](#4-project-structure)
5. [Database Models](#5-database-models)
6. [API Reference](#6-api-reference)
7. [NLP Pipeline](#7-nlp-pipeline)
8. [STT Pipeline](#8-stt-pipeline)
9. [Frontend](#9-frontend)
10. [Setup and Installation](#10-setup-and-installation)
11. [Environment Variables](#11-environment-variables)
12. [Running the Server](#12-running-the-server)
13. [Performance Testing](#13-performance-testing)
14. [Benchmark Results Summary](#14-benchmark-results-summary)
15. [Generating Figures](#15-generating-figures)
16. [User Roles](#16-user-roles)
17. [Known Limitations](#17-known-limitations)

---

## 1. Overview

FPO Kisan Bazaar is a full-stack web application built with **FastAPI** (Python) on the backend and a single-page vanilla JS frontend. Its core purpose is to give small-scale vegetable farmers access to real-time price data from both the local mandi and the Indian government's data.gov.in API, with the ability to query that data by voice in their native language.

The system comprises three integrated subsystems:

| Subsystem | Technology | Purpose |
|---|---|---|
| REST API | FastAPI + MySQL | Prices, auth, alerts, stock, admin |
| Speech-to-Text | faster-whisper (Whisper large-v3) | Transcribe Hindi/Hinglish voice queries |
| NLP Pipeline | RapidFuzz + 6-stage resolver | Intent classification and commodity detection |

---

## 2. Features

### Farmer Portal
- **Voice Query** — record a question in Hindi, Hinglish, or English ("tamatar ka bhav kya hai?") and receive a spoken/text answer with local vs. government mandi prices
- **Market Prices (Mandi Bhav)** — view last 5 days of local and government prices side-by-side with profit/loss comparison
- **Price Voting (Community Trust)** — confirm or flag any posted price within a 12-hour window; raises an alert if enough farmers report it wrong
- **Report Wrong Price** — submit a price discrepancy directly to the admin
- **Seasonal Insights** — compare current month average vs. previous month and same month last year
- **My Stock** — report current stock levels; receive admin assignment when stock is critical
- **Customer Billing** — generate bills with auto-filled local prices, UPI QR code, and Razorpay integration
- **Profit Calculator** — estimate harvest profit given cost per kg and market rate
- **Hindi/English toggle** — entire UI switches language in one click

### Admin Portal
- **Add / Delete Local Rates** — publish daily commodity prices; auto-detects new crops and prompts for alias entry
- **Price Alerts Dashboard** — review and resolve/reject farmer price reports
- **Community Trust Dashboard** — live view of confirm/report vote ratios per price entry, sorted by criticality (CRITICAL / WARNING / OK)
- **Farmer Stock Intelligence** — assign stock quantities, delivery dates, and driver info to critical stock requests
- **Activity Log** — append-only audit trail of every admin action
- **Alias Manager** — add and delete Hindi/Hinglish aliases for commodities without touching code
- **Unmatched Queries** — view voice queries where commodity detection failed, to identify missing aliases

---

## 3. Architecture

```
┌──────────────────────────────────────────────────────────┐
│                     Browser / Client                     │
│        Vanilla JS SPA (Harvest Theme, Bento Grid)        │
└────────────────────────┬─────────────────────────────────┘
                         │ HTTP / REST  +  Audio (OGG)
┌────────────────────────▼─────────────────────────────────┐
│              FastAPI Backend  (uvicorn, 4 workers)        │
│                                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │  Auth    │  │  Prices  │  │  Admin   │  │  Voice   │ │
│  │  Routes  │  │  Routes  │  │  Routes  │  │  Routes  │ │
│  └──────────┘  └────┬─────┘  └──────────┘  └────┬─────┘ │
│                     │                            │        │
│             ┌───────▼──────┐           ┌─────────▼──────┐│
│             │  Commodity   │           │  Voice Pipeline ││
│             │  Resolver    │           │  (STT → NLP →  ││
│             │  (6-stage)   │           │   Price lookup) ││
│             └───────┬──────┘           └────────────────┘│
│                     │                                     │
│  ┌──────────────────▼──────────────────────────────────┐ │
│  │              MySQL  (SQLAlchemy ORM)                 │ │
│  │  localrate · price_entries · commodity_aliases       │ │
│  │  users · price_alerts · farmer_stock · ...           │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                           │
│  ┌──────────────────────────────────────────────────────┐ │
│  │    External: data.gov.in Agmarknet API (cached)      │ │
│  └──────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

**Voice Query flow:**
1. Browser records audio → sends OGG to `POST /api/voice/query`
2. `voice_pipeline.py` calls `stt_provider.py` → faster-whisper transcribes + translates to English
3. `intent_service.py` classifies intent (GET_LATEST_PRICE / GET_LAST_5_DAYS / COMPARE_LOCAL_GOVT)
4. `commodity_resolver.py` resolves the commodity name from Hindi/Hinglish via 6-stage lookup
5. `price_repo.py` fetches local prices; `govt_price_service.py` fetches Agmarknet prices
6. Structured JSON response returned; frontend renders answer text

---

## 4. Project Structure

```
fpo-kisan-bazaar/
│
├── backend/
│   └── app/
│       ├── main.py                    # FastAPI app, router registration, Whisper warmup
│       ├── config/
│       │   ├── database.py            # SQLAlchemy engine (pool_size=20, max_overflow=40)
│       │   └── security.py            # JWT + pbkdf2_sha256 password hashing
│       ├── deps/
│       │   └── auth_deps.py           # get_current_user, require_role, get_db
│       ├── models/                    # SQLAlchemy ORM models
│       │   ├── user.py
│       │   ├── local_rate.py
│       │   ├── price_entry.py
│       │   ├── price_validation.py
│       │   ├── price_alert.py
│       │   ├── price_audit_log.py
│       │   ├── commodity_alias.py
│       │   ├── farmer_stock.py
│       │   ├── admin_handoff_log.py
│       │   └── unmatched_voice_query.py
│       ├── routes/
│       │   ├── auth_routes.py
│       │   ├── price_routes.py        # GET /prices/last-5-days (uses resolver)
│       │   ├── admin_portal_routes.py # Admin CRUD, trust dashboard
│       │   ├── admin_price_routes.py
│       │   ├── voice_query_routes.py  # POST /voice/query
│       │   ├── alert_routes.py
│       │   ├── trust_routes.py
│       │   ├── stock_routes.py
│       │   ├── seasonal_routes.py
│       │   ├── alias_routes.py        # GET/POST/DELETE /admin/aliases
│       │   ├── handoff_routes.py
│       │   └── debug_routes.py
│       ├── services/
│       │   ├── stt_provider.py        # faster-whisper wrapper, warmup
│       │   ├── voice_pipeline.py      # Orchestrates STT → NLP → price lookup
│       │   ├── commodity_resolver.py  # 6-stage multilingual resolver
│       │   ├── intent_service.py      # Keyword heuristic + optional LLM classifier
│       │   ├── govt_price_service.py  # data.gov.in Agmarknet API client
│       │   ├── govt_api.py
│       │   ├── comparison.py
│       │   ├── db_execute.py
│       │   └── sql_guard.py
│       └── repositories/
│           ├── price_repo.py
│           ├── price_entry_repo.py
│           ├── commodity_repo.py
│           └── seasonal_repo.py
│
├── frontend/
│   ├── templates/
│   │   └── index.html                 # Single-page app entry point
│   └── static/
│       ├── script.js                  # Full SPA logic (~850 lines)
│       └── style.css                  # Harvest theme (dark, bento grid, Devanagari fonts)
│
├── database/
│   └── schema.sql                     # Full MySQL schema
│
├── locust_test.py                     # API load test (Phase 1: concurrency, Phase 2: spawn rate)
├── stt_benchmark.py                   # STT latency, RTF, concurrency benchmark
├── nlp_benchmark.py                   # NLP accuracy: fuzzy-only vs 6-stage resolver
├── collect_results.py                 # Reads CSVs → charts + combined_results_summary.csv
├── generate_figures.py                # Publication figures (v3 data)
├── generate_figures_1.py              # Publication figures (v4, updated STT data)
│
├── locust_results/                    # Auto-generated by locust_test.py
├── stt_results/                       # Auto-generated by stt_benchmark.py
├── nlp_results/                       # Auto-generated by nlp_benchmark.py
├── charts/                            # Auto-generated by collect_results.py
├── figures/                           # Auto-generated by generate_figures.py
├── figures_v4/                        # Auto-generated by generate_figures_1.py
├── test_audio/                        # Place 16kHz mono WAV files here for real STT tests
│
├── .env                               # Environment variables (not committed)
├── requirements.txt                   # Python dependencies
└── README.md                          # This file
```

---

## 5. Database Models

| Table | Description |
|---|---|
| `users` | Farmer and admin accounts. Roles: FARMER, ADMIN |
| `localrate` | Daily local mandi prices entered by admin (commodity, variety, grade, arrival_date, local_price) |
| `price_entries` | Published price entries used for voting (links to user) |
| `price_validations` | Farmer votes on price entries (CONFIRM / REPORT, with optional comment) |
| `price_alerts` | Farmer-submitted price discrepancy reports (OPEN / RESOLVED / REJECTED) |
| `price_audit_logs` | Immutable log of every price edit (old_price, new_price, reason) |
| `commodity_aliases` | Hindi/Hinglish/regional aliases → canonical English commodity name |
| `farmer_stock` | Farmer stock reports with admin response (quantity, threshold, status, delivery info) |
| `admin_handoff_log` | Append-only audit trail of all admin actions |
| `unmatched_voice_queries` | Voice queries where commodity detection failed — reviewed by admin to add missing aliases |

The alias table is the key enabler of multilingual voice queries. New crop names or regional spellings are added through the admin portal without any code changes.

---

## 6. API Reference

All routes are prefixed with `/api`.

### Authentication
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/login` | None | Login (returns JWT) |
| GET | `/auth/me` | JWT | Current user info |

### Prices
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/prices/last-5-days?vegetable=&state=&district=` | None | 5-day local + govt price history with anomaly detection. Accepts Hindi/Hinglish via resolver |
| GET | `/prices/cache/status` | None | View in-memory price cache entries |
| DELETE | `/prices/cache/{vegetable}` | None | Clear cache for a commodity |

### Voice
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/voice/query` | JWT | Upload audio (OGG/WAV), returns transcript + intent + price data + answer text |

### Admin — Rates & Alerts
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/admin/rates` | ADMIN | Add a local rate entry. Returns `new_commodity` flag if first entry for that crop |
| DELETE | `/admin/rates/{rate_id}` | ADMIN | Delete a rate entry |
| GET | `/admin/alerts` | ADMIN | List price alerts (filter by status) |
| POST | `/admin/alerts/{id}/resolve` | ADMIN | Resolve or reject a price alert |
| GET | `/admin/trust-summary` | ADMIN | Today's vote summary per price entry (CRITICAL / WARNING / OK) |
| POST | `/admin/price-entry` | ADMIN | Publish a price entry to open the voting window |

### Admin — Aliases & Unmatched Queries
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/admin/aliases` | ADMIN | List all commodity aliases |
| POST | `/admin/aliases` | ADMIN | Add a new alias |
| DELETE | `/admin/aliases/{id}` | ADMIN | Delete an alias (invalidates in-memory cache) |
| GET | `/admin/unmatched-queries` | ADMIN | Voice queries that failed commodity detection |

### Stock
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/stock/report` | FARMER | Report current stock level for a commodity |
| GET | `/stock/my` | FARMER | Get own stock entries |
| GET | `/stock/all` | ADMIN | All farmer stock entries |
| POST | `/stock/{id}/respond` | ADMIN | Assign stock + delivery info |

### Seasonal
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/seasonal/local-summary?vegetable=` | None | Monthly average vs. last month vs. same month last year |

### Trust / Voting
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/trust/vote` | FARMER | Cast a CONFIRM or REPORT vote on a price entry |

---

## 7. NLP Pipeline

### Intent Classification (`intent_service.py`)

A keyword heuristic classifier maps farmer queries to one of three intents. No LLM is required.

| Intent | Example queries |
|---|---|
| `GET_LATEST_PRICE` | "tomato price today", "aaj ka bhav", "tamatar kitne mein hai" |
| `GET_LAST_5_DAYS` | "last 5 days prices", "pichle hafte ka bhav", "trend this week" |
| `COMPARE_LOCAL_GOVT` | "compare local and government price", "sarkari vs local bhav", "mandi rate farq" |

An optional LLM path (OpenAI-compatible) is available for ambiguous queries but is not required for normal operation. Benchmark accuracy: **100% (33/33)** across English, Hindi, and Hinglish inputs. Mean inference latency: **< 5 µs**.

### Commodity Detection (`commodity_resolver.py`)

The 6-stage resolver processes raw query text (which may contain untranslated Hindi words) and returns the canonical English commodity name from the database.

```
Stage 1 — Exact match        "Tomato" → "Tomato"           (dictionary lookup)
Stage 2 — Alias (full phrase) "tamatar" → "Tomato"          (commodity_aliases table)
Stage 3 — Token alias         "tamatar ka bhav" → "Tomato"  (word/bigram extraction + alias lookup)
Stage 4 — Substring match     "tomato price" → "Tomato"     (containment check)
Stage 5 — Fuzzy phrase        "tomatoe" → "Tomato"          (RapidFuzz WRatio/partial_ratio/token_set_ratio ensemble, threshold 60–70)
Stage 6 — Token fuzzy         "bhav tamtr" → "Tomato"       (token-level fuzzy fallback)
```

The alias table is loaded once into memory on first request and invalidated whenever the admin adds or removes an alias. No Python code changes are required to support new crops or regional names.

**Benchmark accuracy:**
| Input Type | Fuzzy-only | 6-stage Resolver |
|---|---|---|
| Exact English | 100% | 100% |
| Hinglish | 13.3% | 100% |
| Hindi word | 10.0% | 100% |
| Typo | 100% | 100% |
| Negative (no commodity) | 100% | 100% |
| **Overall (42 cases)** | **47.6%** | **100.0%** |

---

## 8. STT Pipeline

### Model Configuration (`stt_provider.py`)

| Setting | Value |
|---|---|
| Model | Whisper large-v3 |
| Device | CUDA (NVIDIA GPU) |
| Compute type | int8_float16 |
| Library | faster-whisper 1.2.1 |
| Cold start | ~19 s (mitigated by warmup at server startup) |

The server warms up the model on startup by running a silent 0.5-second inference, which compiles CUDA kernels so the first real request is not delayed.

A **fallback chain** is built in for environments with less VRAM:
`large-v3 int8_float16` → `large-v3 int8` → `medium float16` → `medium int8_float16` → `medium cpu int8` → `small cpu int8`

### Performance (RTX 4060 Laptop GPU, 8 GB VRAM)

| Audio Duration | Mean Latency | RTF |
|---|---|---|
| 1 s | 389 ms | 0.389 |
| 2 s | 413 ms | 0.207 |
| 3 s | 384 ms | 0.128 |
| 5 s | 268 ms | 0.054 |
| 10 s | 280 ms | 0.028 |
| 20 s | 289 ms | 0.014 |

Short clips (1–3 s) exhibit elevated latency due to Voice Activity Detection (VAD) padding overhead. All RTF values are well below 1.0 (real-time boundary). For typical voice queries (3–10 s), the system transcribes 8–35x faster than real time.

---

## 9. Frontend

The frontend is a single-page vanilla JavaScript application served as a static file from FastAPI. No build step is required.

**Layout (Bento Grid):**
- **Farmer view** — 2-column responsive bento grid: Billing + Voice (row 1), Market Prices + Report Wrong Price (row 2), Seasonal Insights + My Stock (row 3)
- **Admin view** — tabbed interface: Add Rate | Alerts | Trust Dashboard | Stock Intelligence | Activity Log | Alias Manager | Unmatched Queries

**Design:**
- Harvest/agricultural dark theme with animated canvas background (wheat field, sunrise, birds)
- CSS variables for consistent theming (`--wheat`, `--terra`, `--leaf`, `--soil`)
- Fonts: Literata (headings), DM Sans (body), Noto Sans Devanagari (Hindi text)
- Hindi/English toggle — switches all labelled UI elements using a `data-key` attribute map
- Admin portal auto-polls every 30 seconds when the tab is visible

**Audio recording:**
- Uses the browser MediaRecorder API to capture OGG audio
- Sends blob to `POST /api/voice/query` with JWT authentication
- Displays transcript, detected language, and answer text

---

## 10. Setup and Installation

### Prerequisites

- Python 3.10+
- MySQL 8.0+ (running locally, database named `fpo`)
- NVIDIA GPU with CUDA (for STT; CPU fallback available but slow)
- Node.js (only needed if using the docx skill for documentation generation)

### Step 1 — Clone and install Python dependencies

```bash
git clone <repo-url>
cd fpo-kisan-bazaar
pip install -r requirements.txt
```

Key dependencies:
```
fastapi
uvicorn[standard]
sqlalchemy
pymysql
python-jose[cryptography]
passlib
faster-whisper
rapidfuzz
requests
python-dotenv
locust              # for load testing only
matplotlib pandas numpy   # for benchmark charts only
```

### Step 2 — Configure the database

```sql
CREATE DATABASE fpo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then apply the schema:
```bash
mysql -u root -p fpo < database/schema.sql
```

### Step 3 — Create the `.env` file

```bash
cp .env.example .env   # or create manually — see Environment Variables section below
```

### Step 4 — Seed users

```bash
cd backend
python create_users.py
```

This creates `admin1` (password: `admin123`) and `farmer1`–`farmer10` (password: `farmer123`). Change passwords in production.

### Step 5 — Start the server

```bash
# Windows
set WHISPER_MODEL=large-v3
set WHISPER_DEVICE=cuda
set WHISPER_COMPUTE_TYPE=int8_float16
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4

# Linux / macOS
WHISPER_MODEL=large-v3 WHISPER_DEVICE=cuda WHISPER_COMPUTE_TYPE=int8_float16 \
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The app will be available at `http://localhost:8000`.

---

## 11. Environment Variables

| Variable | Default | Description |
|---|---|---|
| `JWT_SECRET` | `dev_secret_change_me` | **Change in production.** Used to sign JWTs |
| `JWT_ALG` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_HOURS` | `24` | JWT expiry duration |
| `WHISPER_MODEL` | `large-v3` | Whisper model name |
| `WHISPER_DEVICE` | `cuda` | `cuda` or `cpu` |
| `WHISPER_COMPUTE_TYPE` | `int8_float16` | Quantisation type (see STT section) |
| `GOVT_API_KEY` | *(sample key)* | data.gov.in API key for Agmarknet prices |
| `DATA_GOV_API_KEY` | *(sample key)* | Alias for `GOVT_API_KEY` |
| `KMP_DUPLICATE_LIB_OK` | `TRUE` | Required on Windows with Anaconda + PyTorch |
| `OMP_NUM_THREADS` | `4` | OpenMP thread count |

---

## 12. Running the Server

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4 --log-level info
```

On startup, the server will:
1. Connect to MySQL and run `CREATE TABLE IF NOT EXISTS` for all models
2. Upsert seed users (admin1, farmer1–10)
3. Run Whisper model warmup in a background thread (prevents 19 s cold-start on first voice query)
4. Begin serving requests

The API docs (Swagger UI) are available at `http://localhost:8000/docs`.

---

## 13. Performance Testing

Three benchmark scripts are provided. Run them from the project root (not from `backend/`).

### API Load Test (Locust)

Requires the FastAPI server to be running first.

```bash
python locust_test.py
```

Runs 9 scenarios automatically (~15–20 minutes total):
- **Phase 1** — Concurrency scaling: 10, 25, 50, 100, 200 simultaneous users
- **Phase 2** — Spawn rate comparison: 5/s, 10/s, 25/s, 50/s at 50 users fixed

Traffic mix: 70% English endpoints, 30% Hindi/Hinglish (tests the alias resolver path).

**Output** → `locust_results/`
- Per-scenario CSVs with per-endpoint latency, RPS, failure rate
- `comparison_summary_<timestamp>.csv` — one aggregated row per scenario

To use the Locust web UI instead:
```bash
locust -f locust_test.py --host http://localhost:8000
# Open http://localhost:8089
```

### STT Benchmark

```bash
set WHISPER_COMPUTE_TYPE=int8_float16   # Windows
python stt_benchmark.py
```

Tests performed:
1. Cold-start vs warm-start latency
2. Latency vs audio duration (1–20 s, 5 repetitions each)
3. Real-Time Factor (RTF)
4. Concurrent transcription (1, 2, 4, 8 users)
5. Transcribe vs Translate mode comparison
6. Real audio files from `test_audio/` (if present)

**Output** → `stt_results/`
- `stt_benchmark_<ts>.csv`
- `stt_duration_summary_<ts>.csv`
- `stt_concurrency_<ts>.csv`
- `stt_system_info.json`

To test with real Hindi/Hinglish audio, place 16kHz mono WAV files in `test_audio/`:
```bash
ffmpeg -i input.mp3 -ar 16000 -ac 1 output.wav
```

### NLP Benchmark

```bash
python nlp_benchmark.py
```

Tests commodity detection (fuzzy-only vs 6-stage resolver) and intent classification across 42 + 33 test cases covering English, Hinglish, and Hindi inputs.

**Output** → `nlp_results/`
- `nlp_commodity_results_<ts>.csv`
- `nlp_intent_results_<ts>.csv`
- `nlp_commodity_by_type_<ts>.csv`
- `nlp_summary_<ts>.json`

### Generate Charts

After running any or all of the above:

```bash
python collect_results.py
```

**Output** → `charts/`
- `locust_throughput_vs_users.png`
- `locust_latency_vs_users.png`
- `locust_failure_rate.png`
- `locust_spawn_rate_comparison.png`
- `locust_endpoint_breakdown.png`
- `stt_latency_vs_duration.png`
- `stt_concurrency_throughput.png`
- `combined_results_summary.csv`

---

## 14. Benchmark Results Summary

### API (Locust — 4 uvicorn workers, FastAPI + MySQL)

| Concurrent Users | Throughput (RPS) | p50 Latency (ms) | p95 Latency (ms) | Failure Rate |
|---|---|---|---|---|
| 10 | 3.0 | 195 | 1,558* | 0.00% |
| 25 | 7.7 | 180 | 840 | 0.00% |
| 50 | 15.7 | 190 | 844 | 0.00% |
| 100 | 30.9 | 194 | 865 | 0.11% |
| 200 | 59.5 | 269 | 1,320 | 0.08% |

*p95 at 10 users is elevated due to MySQL connection pool cold-start on first requests.

Spawn rate has negligible effect on throughput (14.9–15.9 RPS). p95 rises modestly at 50/s spawn rate due to transient connection bursting.

### STT (Whisper large-v3, int8_float16, RTX 4060 Laptop GPU)

All RTF values < 1.0. Stable region (5–20 s clips): mean ~279 ms, RTF 0.014–0.054.

### NLP

- **Intent classification**: 100% accuracy (33/33), < 5 µs latency
- **Commodity detection**: 47.6% (fuzzy-only) → **100.0%** (6-stage resolver) on 42 test cases

---

## 15. Generating Figures

Two figure generators produce publication-ready PNG charts from the hardcoded benchmark data:

```bash
python generate_figures.py     # → figures/   (9 figures, v3 STT data)
python generate_figures_1.py   # → figures_v4/ (9 figures, updated STT data + VAD annotations)
```

Figures generated:
1. API Throughput vs Concurrent Users
2. API Latency Percentiles (p50, p95) vs Concurrent Users
3. API Failure Rate per Load Level
4. Spawn Rate Effect on Throughput and Latency
5. STT Transcription Latency vs Audio Duration (with VAD region annotation)
6. STT Real-Time Factor vs Audio Duration
7. STT Concurrency: Throughput and Latency
8. NLP Commodity Detection: Fuzzy-only vs 6-stage Resolver by Input Type
9. NLP Intent Classification Per-class Precision / Recall / F1

---

## 16. User Roles

| Role | Credentials | Access |
|---|---|---|
| `FARMER` | farmer1–farmer10 / farmer123 | Prices, voice query, voting, alerts, stock, billing |
| `ADMIN` | admin1 / admin123 | All farmer features + rate management, alerts resolution, trust dashboard, stock management, alias manager, unmatched queries, activity log |

Role is enforced via JWT claims and the `require_role()` FastAPI dependency. Attempting to access admin endpoints as a farmer returns HTTP 403.

---

## 17. Known Limitations

- **STT concurrency**: GPU inference is sequential. Latency scales linearly with concurrent users (267 ms at 1 user → 1,570 ms at 8 users). For multi-user production deployments, horizontal scaling (multiple instances) or batched inference is required.
- **Whisper cold start**: 19.4 s on first load. Mitigated by server startup warmup, but serverless or auto-scaling deployments would need a dedicated warm instance strategy.
- **Alias dictionary coverage**: The commodity resolver achieves 100% accuracy on the current test suite but depends entirely on the `commodity_aliases` table. Commodities or regional spellings not in the table will fall through to fuzzy matching and may fail on very dissimilar names. Admins should monitor the Unmatched Queries dashboard and add aliases as needed.
- **Government API dependency**: Price data from data.gov.in may be delayed, unavailable, or return empty results for some commodity/district combinations. The system gracefully handles missing government data and shows local prices only when the API is unavailable.
- **Single-language voice output**: The `answer_text` field returned by the voice pipeline is in Hinglish (mixed Hindi/English). Full Hindi TTS is not implemented.
- **No HTTPS in development**: The default setup runs on HTTP. Production deployments should be placed behind a reverse proxy (nginx) with TLS termination.
