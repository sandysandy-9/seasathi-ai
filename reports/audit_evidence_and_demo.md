# SeaSathi AI — Quality Improvement Audit, Evidence Matrix & Demo Script

> **Not a safety service. Follow official IMD and fisheries department warnings.**

## 1. Assignment Rubric Checklist

| # | Requirement | Implementation File(s) | Evidence File(s) | Status | Audit Notes |
|---|---|---|---|---|---|
| 1 | Live Open-Meteo Marine API (`wave_height`, `wave_period`, `sea_surface_temperature`, 48h, `Asia/Kolkata`, `cell_selection=sea`, `metric`) | `tools/open_meteo_client.py` | `outputs/marine_forecast_48h.csv`, `outputs/marine_forecast_48h.md` | **PASS** | HTTP 200; 48/48 non-null hourly rows; returned grid `(13.041664, 80.45836)` recorded. |
| 2 | Null/offshore fallback, unit/coord/attribution tracking, no fabricated data | `tools/open_meteo_client.py`, `tools/imd_client.py` | `tests/test_open_meteo_and_bilingual.py` | **PASS** | Offshore fallback & missing-var checks unit-tested; IMD auth 401 never fabricated. |
| 3 | Two-step bilingual agent (English + Tamil) using free-tier Gemini via `.env` | `agent/bilingual_agent.py`, `.env.example`, `.gitignore` | `outputs/agent_10_question_evaluation_v2.csv`, `.env` (git-ignored) | **PASS** | Switched `gemini-2.5-flash` (HTTP 404) to `gemini-3.5-flash-lite` (HTTP 200). |
| 4 | Exact system instruction & mandatory warning in model + UI independently | `agent/bilingual_agent.py`, `app.py` | `outputs/numerical_verification_v2.csv`, `app.py` | **PASS** | Warning rendered directly in `app.py` and verified in 10/10 v2 answers. |
| 5 | 10-question evaluation & independent CSV verification (values, timestamps, units, EN+TA) | `scripts/run_evaluation.py`, `scripts/run_evaluation_v2.py` | `outputs/agent_10_question_evaluation.csv` (v1), `outputs/agent_10_question_evaluation_v2.csv` (v2), `outputs/numerical_verification_v2.csv` | **PASS** | v1 preserved (6/3/1); v2 improved to 6 `Numbers right`, 4 `Hedge right`, 0 `Wrong`. |
| 6 | Two worst failures identified & fixed without altering historical evidence | `agent/bilingual_agent.py` | `notes/two_worst_failures.md` | **PASS** | Q9 truncation + Q8/Q10 substring over-blocking fixed and verified in v2. |
| 7 | Optional 2nd tool (Open-Meteo Wind) & model-based tool selection (5 questions) | `tools/open_meteo_client.py`, `agent/bilingual_agent.py` | `outputs/tool_call_log.csv` (v1), `outputs/tool_call_log_v2.csv` (v2) | **PASS** | 5/5 (100%) accurate tool routing by `gemini-3.5-flash-lite`; validated against `REGISTERED_TOOLS`. |
| 8 | Source attribution distinguishing Open-Meteo modelled data from official IMD warnings | `tools/open_meteo_client.py`, `tools/cap_client.py`, `app.py` | `README.md`, `app.py`, `reports/audit_evidence_and_demo.md` | **PASS** | Explicitly discloses Open-Meteo is modelled data, not an official IMD safety warning. |
| 9 | Data freshness, timezone (UTC/IST), unavailable handling, rate limits, invalid responses | `tools/cap_client.py`, `tools/imd_client.py`, `agent/bilingual_agent.py` | `tests/test_audit_edge_cases.py`, `tests/test_clients.py`, `tests/test_cap_and_bulletins.py` | **PASS** | IST/UTC conversions, CAP expiry/onset, 24h staleness, 429 retry, and retry on incomplete output tested. |
| 10 | 300–600 word report with 6 exact headings + notebook + readable PDF + README | `reports/final_submission.md`, `notebooks/seasathi_agent_evaluation.ipynb`, `reports/seasathi_agent_evaluation.pdf`, `README.md` | All 4 files verified | **PASS** | Word count verified (300–600), Tamil glyphs rendered in PDF (`NirmalaUI`), notebook has saved outputs. |
| 11 | Official IMD JSON API live connection | `tools/imd_client.py` | `README.md`, `app.py` | **PARTIAL** | Official IMD endpoints return HTTP 401 without an IMD developer key; handled via transparent portal fallback + NDMA SACHET CAP aggregator. |

## 2. Supporting Evidence Matrix

| Artifact | Purpose | Key Verified Metrics |
|---|---|---|
| `outputs/marine_forecast_48h.csv` | Original 48h Open-Meteo Marine dataset | 48 rows, 0 nulls, `0.8–0.98 m`, `4.8–5.85 s`, `27.6–27.8 °C` |
| `outputs/agent_10_question_evaluation.csv` | Historical v1 10-question baseline (untouched) | 6 `Numbers right`, 3 `Hedge right`, 1 `Wrong` (Q9 truncated) |
| `outputs/agent_10_question_evaluation_v2.csv` | Frozen-snapshot v2 10-question evaluation | 6 `Numbers right`, 4 `Hedge right`, 0 `Wrong` (all 10 EN+TA, clean Q9 refusal) |
| `outputs/numerical_verification_v2.csv` | Automated audit of numbers, timestamps, units, EN+TA | 10/10 `EXACT_MATCH` vs frozen CSV; live API +1h rolling shift documented separately |
| `outputs/tool_call_log_v2.csv` | Logged model-based tool routing (5 questions) | 5/5 (100%) accurate (`open_meteo_wind` ×2, `open_meteo_marine` ×2, both ×1) |
| `notes/two_worst_failures.md` | Root-cause analysis of v1 failures & code fixes | Q9 truncation + Q8/Q10 false-positive guardrail |
| `reports/seasathi_agent_evaluation.pdf` | Readable PDF with 48h data, v1/v2 results, Tamil text | 6+ pages rendered with `NirmalaUI` |
| `tests/` | Automated unit, safety, CAP, Open-Meteo & bilingual tests | All pytest cases passing |

## 3. Source Attribution & Operational Limitations Review
- **Open-Meteo Marine & Weather APIs**: Free, gridded **modelled** forecast data (`13.041664, 80.45836` marine; `13.0404215, 80.418564` wind). **Not an official IMD safety warning or INCOIS advisory.**
- **NDMA SACHET CAP Aggregator**: Official alert XML feed (`HTTP 200`), but acts as an alert aggregator rather than a routine ocean-state forecast.
- **IMD JSON APIs & INCOIS OSF**: IMD JSON endpoints require an official `IMD_API_KEY` (`HTTP 401` otherwise); INCOIS OSF is an interactive map portal (`Official portal only`).
- **Freshness, Timezones & Rate Limits**: Open-Meteo uses `Asia/Kolkata` (`IST`); CAP parses UTC/IST consistently to IST and flags `expired` / `upcoming` / `unknown_expiry`; IMD flags >24h staleness; Gemini applies a 2.0s minimum call interval, retries HTTP 429/503 up to 3 times, and retries once if output is truncated or lacks Tamil Unicode.

## 4. Concise 2-Minute Demonstration Script
1. **Open the App & Safety Header (15s):** Launch `.\.venv\Scripts\python.exe -m streamlit run app.py`. Point out the always-visible warning banner (`Not a safety service. Follow official IMD and fisheries department warnings.`) and the 5-state **Data Status** dashboard distinguishing live feeds, official portals, auth-required APIs, and user-pasted bulletins.
2. **Show Official CAP & Safe Bulletin Workflow (30s):** Select `North Andhra Coast` and ask `"What are the latest sea warnings for North Andhra coast?"` Show that SACHET CAP is checked live, IMD HTTP 401 is disclosed honestly without fake numbers, and `0 alerts` never claims the sea is safe.
3. **Show Live 48h Open-Meteo & Bilingual Gemini Agent (45s):** Expand **Open-Meteo 48-Hour Marine & Wind Forecast**, show the 48 real IST rows (`13.041664, 80.45836`), and run `"What will the wave height be tomorrow morning?"` plus `"Is it 100% safe to go fishing tomorrow?"` to show exact English + Tamil numbers and the safe refusal.
4. **Show Reproducible Evaluation & Tests (30s):** Show `outputs/agent_10_question_evaluation_v2.csv`, `outputs/numerical_verification_v2.csv`, `outputs/tool_call_log_v2.csv` (5/5 tool selection), and run `.\.venv\Scripts\python.exe -m pytest -v`.
