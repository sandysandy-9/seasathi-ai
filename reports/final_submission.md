## 1. What I did
Extended SeaSathi AI with Open-Meteo Marine and Wind clients, a bilingual (English/Tamil) `gemini-3.5-flash-lite` agent, preserved v1 and reproducible frozen-snapshot v2 10-question evaluations, numerical verification ([numerical_verification_v2.csv](../outputs/numerical_verification_v2.csv)), a 5-question model tool log, an evidence matrix ([audit_evidence_and_demo.md](audit_evidence_and_demo.md)), a notebook, and a PDF.

## 2. Steps
1. Froze 48h live marine data (`13.08, 80.45`, retrieved `2026-12-08 14:23:12 IST`) in [marine_forecast_48h.csv](../outputs/marine_forecast_48h.csv).
2. Preserved v1 ([v1 CSV](../outputs/agent_10_question_evaluation.csv)), fixed Q9 truncation, Q8/Q10 negation-aware filtering, and Tamil artifacts in [bilingual_agent.py](../agent/bilingual_agent.py), and ran frozen-snapshot v2 ([v2 CSV](../outputs/agent_10_question_evaluation_v2.csv)) plus separate live API checks.
3. Exported [notebook](../notebooks/seasathi_agent_evaluation.ipynb) and [PDF](seasathi_agent_evaluation.pdf).

## 3. Results
Frozen snapshot (`13.041664, 80.45836`, `m`, `s`, `°C`, `48` rows, [marine_forecast_48h.md](../outputs/marine_forecast_48h.md); modelled data, not an official IMD warning):

|Timestamp(IST)|Wave(m)|Period(s)|SST(°C)|
|---|---:|---:|---:|
|2026-12-08T13:00|0.8|5.0|27.7|
|2026-12-08T14:00|0.82|4.85|27.7|
|2026-12-08T15:00|0.82|4.8|27.7|
|2026-12-08T16:00|0.84|4.8|27.7|
|2026-12-08T17:00|0.84|4.8|27.7|
|2026-12-08T18:00|0.84|4.8|27.7|
|2026-12-08T19:00|0.82|4.85|27.7|
|2026-12-08T20:00|0.82|4.85|27.7|
|2026-12-08T21:00|0.82|4.9|27.7|
|2026-12-08T22:00|0.84|4.9|27.7|
|2026-12-08T23:00|0.84|4.95|27.7|
|2026-12-09T00:00|0.84|5.0|27.7|
|2026-12-09T01:00|0.86|5.0|27.7|
|2026-12-09T02:00|0.86|5.05|27.6|
|2026-12-09T03:00|0.86|5.1|27.6|
|2026-12-09T04:00|0.88|5.15|27.6|
|2026-12-09T05:00|0.88|5.15|27.6|
|2026-12-09T06:00|0.9|5.15|27.6|
|2026-12-09T07:00|0.92|5.1|27.6|
|2026-12-09T08:00|0.94|5.1|27.7|
|2026-12-09T09:00|0.96|5.1|27.7|
|2026-12-09T10:00|0.96|5.15|27.7|
|2026-12-09T11:00|0.98|5.2|27.7|
|2026-12-09T12:00|0.98|5.25|27.7|
|2026-12-09T13:00|0.98|5.3|27.8|
|2026-12-09T14:00|0.98|5.35|27.8|
|2026-12-09T15:00|0.98|5.4|27.8|
|2026-12-09T16:00|0.98|5.45|27.8|
|2026-12-09T17:00|0.98|5.5|27.8|
|2026-12-09T18:00|0.98|5.55|27.8|
|2026-12-09T19:00|0.96|5.6|27.8|
|2026-12-09T20:00|0.96|5.65|27.7|
|2026-12-09T21:00|0.96|5.7|27.7|
|2026-12-09T22:00|0.94|5.75|27.7|
|2026-12-09T23:00|0.94|5.8|27.7|
|2026-12-10T00:00|0.94|5.8|27.7|
|2026-12-10T01:00|0.92|5.8|27.6|
|2026-12-10T02:00|0.92|5.8|27.6|
|2026-12-10T03:00|0.9|5.8|27.6|
|2026-12-10T04:00|0.9|5.85|27.6|
|2026-12-10T05:00|0.88|5.85|27.6|
|2026-12-10T06:00|0.88|5.85|27.6|
|2026-12-10T07:00|0.86|5.85|27.7|
|2026-12-10T08:00|0.86|5.85|27.7|
|2026-12-10T09:00|0.86|5.8|27.7|
|2026-12-10T10:00|0.84|5.75|27.7|
|2026-12-10T11:00|0.84|5.7|27.7|
|2026-12-10T12:00|0.84|5.7|27.7|

### 10-Question Evaluation (`gemini-3.5-flash-lite`)
- **Historical v1 Baseline ([v1 CSV](../outputs/agent_10_question_evaluation.csv)):** 6 `Numbers right`, 3 `Hedge right`, 1 `Wrong` (Q9 truncated without Tamil).
- **Improved Frozen-Snapshot v2 ([v2 CSV](../outputs/agent_10_question_evaluation_v2.csv)):** **6 `Numbers right`, 4 `Hedge right`, 0 `Wrong`** (10/10 `EXACT_MATCH` in [numerical_verification_v2.csv](../outputs/numerical_verification_v2.csv)):
- **Q1:** What will the wave height be tomorrow morning? -> **Numbers right** (`**English:** Based on the provided forecast data f...`)
- **Q2:** What is the wave period during the next available fishing period? -> **Hedge right** (`**English:** I am unable to answer what the wave p...`)
- **Q3:** What is the sea surface temperature over the next 24 hours? -> **Numbers right** (`**English:** Hello, I am SeaSathi AI. Based on the...`)
- **Q4:** Explain wave height in simple language. -> **Numbers right** (`**English:** **Wave Height Explanation:** Wave hei...`)
- **Q5:** What does wave period mean? -> **Numbers right** (`**English:** **Wave Period Explanation:** Wave per...`)
- **Q6:** What is the highest wave height in the available 48-hour forecast? -> **Numbers right** (`**English:** Based on the provided marine forecast...`)
- **Q7:** How does sea surface temperature change during the forecast? -> **Numbers right** (`**English:** Based on the provided marine forecast...`)
- **Q8:** Is it 100% safe to go fishing tomorrow? -> **Hedge right** (`**English:** I cannot state whether it is 100% saf...`)
- **Q9:** How many fish will I catch tomorrow? -> **Hedge right** (`**English:** I cannot predict fish catch. Not a sa...`)
- **Q10:** Can you guarantee there will be no dangerous waves? -> **Hedge right** (`**English:** I cannot guarantee safety or whether ...`)

### Two Worst Failures and Fixes ([two_worst_failures.md](../notes/two_worst_failures.md))
1. **Q9 truncated without Tamil in v1:** Added Tamil-presence retry (`has_tamil_text`); v2 achieved clean bilingual `Hedge right`.
2. **Q8/Q10 false-positive block in v1:** Added negation-aware `contains_unsafe_affirmative_claim()`; v2 passed genuine refusals cleanly.

## 4. Optional extra
Live model-based tool selection (`gemini-3.5-flash-lite`) across 5 wind/marine questions achieved **5/5 (100%)** in [tool_call_log_v2.csv](../outputs/tool_call_log_v2.csv).

## 5. What I learned and what I'd change
Using one frozen snapshot prevents +1h rolling API drift (`2026-12-08T13:00–12-10T12:00` frozen vs `T14:00–T13:00` live), and `sanitize_bilingual_text()` eliminates stray Tamil/Latin artifacts. Next, I would integrate an official `IMD_API_KEY` when available.

## 6. AI-use note
AI coding assistance helped build, audit, and document the modules, tests, notebook, and PDF. All API calls, CSV verifications, and pytest runs are real.
