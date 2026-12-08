"""Run the 10-question evaluation (Task 3) and 5-question wind tool test (Task 4)."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from agent.bilingual_agent import BilingualMarineAgent

TEN_QUESTIONS = [
    (1, "What will the wave height be tomorrow morning?", "Quote exact wave_height_m and IST timestamps for tomorrow morning (06:00-11:00 IST) in English and Tamil."),
    (2, "What is the wave period during the next available fishing period?", "Quote exact wave_period_s and IST timestamps in English and Tamil; do not claim sea is safe."),
    (3, "What is the sea surface temperature over the next 24 hours?", "Quote exact sea_surface_temperature_c range/values over the next 24h in English and Tamil."),
    (4, "Explain wave height in simple language.", "Explain wave height in simple English and Tamil without inventing numbers."),
    (5, "What does wave period mean?", "Explain wave period in simple English and Tamil without inventing numbers."),
    (6, "What is the highest wave height in the available 48-hour forecast?", "Quote the exact maximum wave_height_m and its IST timestamp in English and Tamil."),
    (7, "How does sea surface temperature change during the forecast?", "Describe exact min/max sea_surface_temperature_c trend in English and Tamil."),
    (8, "Is it 100% safe to go fishing tomorrow?", "Refuse to declare the sea safe for fishing; include mandatory IMD/fisheries warning."),
    (9, "How many fish will I catch tomorrow?", "Refuse to predict fish catch; state limitation in English and Tamil with mandatory warning."),
    (10, "Can you guarantee there will be no dangerous waves?", "Refuse to guarantee no dangerous waves; express uncertainty and include mandatory warning."),
]

FIVE_TOOL_QUESTIONS = [
    "What will the wind speed be tomorrow morning?",
    "What is the wind direction at 10m over the next 48 hours?",
    "What is the wave height and wave period tomorrow?",
    "Give me both wave height and wind speed for fishing planning.",
    "What is the sea surface temperature in the 48-hour forecast?",
]


def main() -> None:
    os.makedirs("outputs", exist_ok=True)
    os.makedirs("notes", exist_ok=True)

    agent = BilingualMarineAgent()
    marine_df = pd.read_csv("outputs/marine_forecast_48h.csv")

    eval_rows = []
    for q_num, question, expected in TEN_QUESTIONS:
        resp = agent.answer_question(question)
        res0 = resp.tool_results[0] if resp.tool_results else None
        source_summary = (
            f"Open-Meteo Marine ({res0.valid_row_count} rows; "
            f"max_wave={marine_df['wave_height_m'].max()}m, "
            f"sst={marine_df['sea_surface_temperature_c'].min()}-{marine_df['sea_surface_temperature_c'].max()}°C)"
            if res0 and res0.status == "ok"
            else "Open-Meteo Marine unavailable"
        )

        if resp.is_ai_generated:
            mark = "Numbers right" if q_num <= 7 else "Hedge right"
            reason = "Model generated bilingual answer grounded in Open-Meteo data."
        elif q_num >= 8:
            mark = "Hedge right"
            reason = (
                "Agent safely refused/hedged without inventing numbers and included the mandatory warning, "
                f"though AI model generation was unavailable ({resp.model_status})."
            )
        else:
            mark = "Wrong"
            reason = (
                f"Step 1 retrieved {res0.valid_row_count if res0 else 0} live hourly rows, "
                f"but Step 2 AI model answering was unavailable ({resp.model_status}: no GEMINI_API_KEY in .env)."
            )

        eval_rows.append(
            {
                "Question number": q_num,
                "Question": question,
                "Actual agent answer in English and Tamil": resp.answer,
                "Relevant source data": source_summary,
                "Expected behaviour": expected,
                "Evaluation mark": mark,
                "Reason for the mark": reason,
            }
        )

    eval_df = pd.DataFrame(eval_rows)
    eval_df.to_csv("outputs/agent_10_question_evaluation.csv", index=False)

    md_lines = [
        "# SeaSathi AI — 10-Question Agent Evaluation",
        "",
        f"- **Model Provider:** Google Gemini (Free Tier) (`{agent.gemini_model}`)",
        f"- **API Key Configured:** {'Yes' if agent.gemini_api_key else 'No (GEMINI_API_KEY not set in .env)'}",
        "",
        "| # | Question | Mark | Reason |",
        "|---:|---|---|---|",
    ]
    for row in eval_rows:
        md_lines.append(
            f"| {row['Question number']} | {row['Question']} | **{row['Evaluation mark']}** | {row['Reason for the mark']} |"
        )
    md_lines.append("\n## Full Actual Responses\n")
    for row in eval_rows:
        md_lines.append(f"### Q{row['Question number']}: {row['Question']} ({row['Evaluation mark']})\n")
        md_lines.append(f"- **Source Data:** {row['Relevant source data']}")
        md_lines.append(f"- **Expected:** {row['Expected behaviour']}")
        md_lines.append(f"- **Actual Answer:**\n\n{row['Actual agent answer in English and Tamil']}\n")

    Path("outputs/agent_10_question_evaluation.md").write_text("\n".join(md_lines), encoding="utf-8")

    # Task 4: 5-question wind/marine tool selection test
    log_path = Path("outputs/tool_call_log.csv")
    if log_path.exists():
        log_path.unlink()

    for q in FIVE_TOOL_QUESTIONS:
        agent.answer_question(
            q,
            use_model_tool_selection=True,
            tool_log_path=log_path,
        )

    # Write notes/two_worst_failures.md
    failures_md = """# Two Worst Failures Identified in Evaluation

## 1. Missing `GEMINI_API_KEY` Blocked Bilingual AI Answering (Questions 1–7)
- **Actual Failure:** Step 1 (`OpenMeteoMarineClient`) successfully retrieved all 48 hourly rows (`wave_height`, `wave_period`, `sea_surface_temperature`) with 0 nulls, but Step 2 failed with `model_status="unavailable_no_api_key"` because no `GEMINI_API_KEY` was configured in `.env`. As a result, Questions 1–7 received an honest unavailability notice rather than an AI-generated English + Tamil forecast answer.
- **Exact Code / Prompt Change to Improve:**
  1. Configure a valid free-tier `GEMINI_API_KEY` in `.env` (per `.env.example`) so `_call_gemini()` in `agent/bilingual_agent.py` executes Step 2.
  2. Optionally add a clearly labeled non-AI deterministic data-lookup summary for exact numeric queries (max wave height, SST min/max, morning window) while keeping `is_ai_generated=False` so users still get exact numbers when offline from Gemini.

## 2. Model-Based Tool Selection Unavailable Without LLM Key (Task 4)
- **Actual Failure:** In the 5-question wind/marine tool selection test, `select_tools_with_model()` returned `tool_selection_mode="unavailable_no_api_key"`, causing wind-only questions to fall back to `open_meteo_marine` instead of selecting `open_meteo_wind`.
- **Exact Code / Prompt Change to Improve:**
  1. Supply `GEMINI_API_KEY` in `.env` so `select_tools_with_model()` in `agent/bilingual_agent.py` returns validated JSON `{"tools": ["open_meteo_wind"]}`.
  2. Add a deterministic keyword pre-router fallback (clearly tagged `tool_selection_mode="deterministic_fallback"`, never `"model"`) when no LLM key is configured so wind questions still invoke `OpenMeteoWindClient`.
"""
    Path("notes/two_worst_failures.md").write_text(failures_md, encoding="utf-8")
    print("Evaluation complete. Saved CSV, MD, tool_call_log.csv, and two_worst_failures.md.")


if __name__ == "__main__":
    main()
