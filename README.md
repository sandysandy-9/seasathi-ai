# SeaSathi AI – An AI Marine Information Assistant for Fishers

> **Not a safety service. Follow official IMD and fisheries department warnings.**

SeaSathi AI is a Python + Streamlit marine information assistant that helps Indian fishers ask plain-language questions about sea warnings, wave conditions, wind forecasts, and marine bulletins grounded strictly in official **IMD**, **INCOIS**, **NDMA SACHET**, and **Open-Meteo** sources.

## Features
- **Coastal-Area Selector**: North Andhra Coast, South Andhra Coast, North Tamil Nadu Coast, South Tamil Nadu Coast.
- **Live Open-Meteo 48-Hour Marine & Wind Forecasts**:
  - Marine API (`https://marine-api.open-meteo.com/v1/marine`): `wave_height` (m), `wave_period` (s), `sea_surface_temperature` (°C) in `Asia/Kolkata` (IST).
  - Weather Wind API (`https://api.open-meteo.com/v1/forecast`): `wind_speed_10m` (km/h), `wind_direction_10m` (°) in `Asia/Kolkata` (IST).
- **Bilingual Marine Agent (English + Tamil)**:
  - Uses free-tier Google Gemini (`gemini-3.5-flash-lite`) via `.env` (`GEMINI_API_KEY`), with strict grounding, rate-limit handling, and model-based tool selection across registered marine/wind tools.
  - When no API key is configured, honestly reports unavailability without pretending deterministic output is AI-generated.
- **Official CAP Alert Aggregator & Safe Bulletin Explainer**:
  - Retrieves live official CAP 1.2 XML alerts from NDMA SACHET (`https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml`).
  - Explains user-pasted official IMD/INCOIS bulletins in plain language, clearly labeled `User-provided bulletin`.
- **Visible Data-Status Dashboard**:
  - `Live data retrieved` | `Official portal only` | `Authentication required` | `User-provided bulletin` | `Data unavailable`
- **Strict Safety Guardrails**:
  - Always displays: `Not a safety service. Follow official IMD and fisheries department warnings.`
  - Never declares the sea safe for fishing, predicts fish catch, or guarantees no dangerous waves.
  - Directs emergencies to Indian Coast Guard (`1554`), National Emergency (`112`), IMD, INCOIS, and local fisheries/port authorities.

## Project Structure
```text
seasathi-ai/
├── app.py                                  # Streamlit frontend
├── agent/
│   ├── assistant.py                        # Grounded CAP/IMD/INCOIS assistant & safety guardrails
│   ├── bilingual_agent.py                  # Two-step English+Tamil Gemini agent & tool router
│   └── intent_router.py                    # Intent & coastal-area routing
├── tools/
│   ├── cap_client.py                       # NDMA SACHET CAP XML alert aggregator client
│   ├── imd_client.py                       # Official IMD API & portal status client
│   ├── incois_client.py                    # Official INCOIS OSF portal status client
│   └── open_meteo_client.py                # Open-Meteo Marine & Wind 48h API clients
├── utils/
│   └── formatters.py                       # Plain-language glossary, bulletin parser & attribution
├── scripts/
│   └── run_evaluation.py                   # 10-question & 5-wind-question evaluation runner
├── notebooks/
│   └── seasathi_agent_evaluation.ipynb     # Reproducible evaluation notebook
├── outputs/
│   ├── marine_forecast_48h.csv / .md          # Frozen 48h Open-Meteo marine dataset
│   ├── agent_10_question_evaluation.csv/.md   # Historical v1 baseline (6/3/1)
│   ├── agent_10_question_evaluation_v2.csv/.md# Frozen-snapshot v2 evaluation (6/4/0)
│   ├── numerical_verification_v2.csv          # Independent v2 CSV verification (10/10)
│   └── tool_call_log.csv / tool_call_log_v2.csv# Logged model-based tool selections (5/5)
├── notes/
│   └── two_worst_failures.md                  # Failure analysis & exact fixes
├── reports/
│   ├── final_submission.md                    # 300–600 word final project report
│   ├── audit_evidence_and_demo.md             # Rubric checklist, evidence matrix & demo script
│   └── seasathi_agent_evaluation.pdf          # Exported evaluation PDF
├── tests/                                     # Pytest suite (36 tests)
├── .env.example
├── .gitignore
└── requirements.txt
```

## Setup Instructions
1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
   Core dependencies: `streamlit`, `requests`, `pandas`, `python-dotenv`, `pytest`, `nbformat`, `reportlab`, `pypdf`.
3. **Configure environment variables**:
   ```powershell
   Copy-Item .env.example .env
   ```
   - `GEMINI_API_KEY`: Free-tier Google AI Studio key for bilingual English/Tamil answering.
   - `GEMINI_MODEL`: Default `gemini-3.5-flash-lite` (note: `gemini-2.5-flash` returns HTTP 404 for new keys).
   - `IMD_API_KEY`: Optional official IMD API key from `https://api.imd.gov.in`.
   - **Never commit `.env` or expose API keys** (`.env` is listed in `.gitignore`).

## Run the Application
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Run Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## API Attribution & Known Limitations
1. **Open-Meteo Marine & Weather Forecast APIs** (`https://open-meteo.com/`):
   - Provides free, unauthenticated 48-hour gridded marine (`wave_height`, `wave_period`, `sea_surface_temperature`) and wind (`wind_speed_10m`, `wind_direction_10m`) forecasts. Gridded offshore cells may differ slightly from requested coordinates.
2. **NDMA SACHET CAP Feed** (`https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml`):
   - Aggregates official alerts (IMD/INCOIS/SDMAs), **not** a direct ocean-state forecast; 0 matching alerts does not confirm safe sea conditions.
3. **IMD Official JSON API** (`https://api.imd.gov.in/public/api_reference.html`):
   - Documented endpoints (`/api/v1/coastalbulletin`, `/seabulletin`, `/portwarning`) return `HTTP 401 {"error":"API key missing"}` without an official `IMD_API_KEY`.
4. **IMD Marine Forecast Portal & INCOIS OSF** (`https://mausam.imd.gov.in/responsive/marine_forecast.php`, `https://incois.gov.in/oceanservices/osfforecast.jsp`):
   - Interactive web/map portals only (no public unauthenticated JSON REST API).
5. **Verified Evaluation & Test Results**:
   - **Pytest Suite:** `36 passed, 0 failed` (`.\.venv\Scripts\python.exe -m pytest -v`).
   - **Historical v1 Baseline:** `6 Numbers right`, `3 Hedge right`, `1 Wrong` ([agent_10_question_evaluation.csv](outputs/agent_10_question_evaluation.csv)).
   - **Final Frozen-Snapshot v2:** `6 Numbers right`, `4 Hedge right`, `0 Wrong` ([agent_10_question_evaluation_v2.csv](outputs/agent_10_question_evaluation_v2.csv)).
   - **Independent Numerical Verification:** `10/10 EXACT_MATCH` against frozen `outputs/marine_forecast_48h.csv` ([numerical_verification_v2.csv](outputs/numerical_verification_v2.csv)).
   - **Model-Based Wind/Marine Tool Selection:** `5/5 (100%)` ([tool_call_log_v2.csv](outputs/tool_call_log_v2.csv)).
