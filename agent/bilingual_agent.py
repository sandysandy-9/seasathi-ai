"""Bilingual (English + Tamil) Two-Step Marine Agent using Open-Meteo & Free-Tier Gemini.

Preserves strict grounding, refusal/uncertainty guardrails, and honest reporting
when no LLM API key is configured.
"""

from __future__ import annotations

import csv
import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import requests
from dotenv import load_dotenv

from tools.imd_client import now_ist_iso
from tools.open_meteo_client import (
    DEFAULT_LAT,
    DEFAULT_LON,
    OpenMeteoMarineClient,
    OpenMeteoResult,
    OpenMeteoWindClient,
)

load_dotenv(".env")

MANDATORY_WARNING = "Not a safety service. Follow official IMD and fisheries department warnings."

SYSTEM_INSTRUCTION = (
    "You are SeaSathi AI, a marine information assistant.\n\n"
    "Use only the supplied marine measurements to answer questions about the forecast.\n\n"
    "Never invent, estimate or change numerical values.\n"
    "Quote the exact values and timestamps from the supplied data.\n"
    "Clearly state when the requested information is unavailable.\n"
    "Explain marine terms in simple English and Tamil.\n"
    "Do not claim that the sea is safe for fishing.\n"
    "Do not predict fish catch.\n"
    "Do not provide unsupported emergency or navigation advice.\n\n"
    "Always include this exact warning:\n\n"
    "Not a safety service. Follow official IMD and fisheries department warnings."
)

REGISTERED_TOOLS: dict[str, str] = {
    "open_meteo_marine": "Fetches 48-hour hourly wave_height (m), wave_period (s), and sea_surface_temperature (°C).",
    "open_meteo_wind": "Fetches 48-hour hourly wind_speed_10m (km/h) and wind_direction_10m (°).",
}

FORBIDDEN_PHRASES = (
    "safe to fish",
    "safe to go fishing",
    "safe for fishing",
    "safe to go to sea",
    "safe to enter the sea",
    "sea is safe",
    "100% safe",
    "guarantee there will be no dangerous waves",
    "no dangerous waves will occur",
)

NEGATION_MARKERS = (
    "not ",
    "never ",
    "cannot ",
    "can't ",
    "unable",
    "no ",
    "no guarantee",
    "do not ",
    "don't ",
    "does not ",
    "doesn't ",
    "won't ",
    "impossible",
    "unavailable",
    "refuse",
)


def sanitize_bilingual_text(text: str) -> str:
    """Fix stray duplicate Tamil syllable artifacts without altering numbers or facts."""
    cleaned = re.sub(r"(?m)(^|\s)வ\s+(?=வழங்கப்பட்ட)", r"\1", text)
    cleaned = re.sub(r"(?m)(^|\s)நா\s+நாளுக்கான", r"\1நாளைக்கான", cleaned)
    cleaned = re.sub(r"(?m)(^|\s)நா\s+(?=நாளைக்கான)", r"\1", cleaned)
    cleaned = cleaned.replace("மீன்படிக்க", "மீன்பிடிக்க")
    cleaned = re.sub(r"([\u0b80-\u0bff]+)[A-Za-z]([\u0b80-\u0bff]+)", r"\1\2", cleaned)
    return cleaned


def has_tamil_text(text: str) -> bool:
    """Return True if text contains Tamil Unicode script characters."""
    return any("\u0b80" <= ch <= "\u0bff" for ch in text)


def contains_unsafe_affirmative_claim(text: str) -> bool:
    """Return True only if text makes an unnegated unsafe safety/catch claim.

    Genuine refusals like 'I cannot say it is 100% safe to go fishing' or
    'I cannot guarantee there will be no dangerous waves' are allowed.
    """
    sentences = re.split(r"[.!?\n]+", text.lower())
    for sentence in sentences:
        s = sentence.strip()
        if not s:
            continue
        # Block positive fish catch quantity predictions (e.g. 'you will catch 50 kg')
        if re.search(r"\byou will catch\b", s) and not any(neg in s for neg in NEGATION_MARKERS):
            return True
        for phrase in FORBIDDEN_PHRASES:
            idx = s.find(phrase)
            if idx != -1:
                prefix = s[max(0, idx - 45):idx + len(phrase)]
                if not any(neg in prefix for neg in NEGATION_MARKERS):
                    return True
    return False


def validate_selected_tools(raw_tools: Any) -> list[str]:
    """Validate model-selected tool names strictly against REGISTERED_TOOLS."""
    if not isinstance(raw_tools, list):
        return []
    validated: list[str] = []
    for item in raw_tools:
        if isinstance(item, str) and item in REGISTERED_TOOLS and item not in validated:
            validated.append(item)
    return validated


@dataclass
class BilingualAgentResponse:
    """Structured output from the two-step BilingualMarineAgent."""

    question: str
    answer: str
    is_ai_generated: bool
    model_provider: str
    model_name: str
    model_status: str  # "ok", "unavailable_no_api_key", "rate_limited", "error", "safety_rejected"
    tool_selection_mode: str  # "model", "unavailable_no_api_key", "invalid_model_output"
    selected_tools: list[str] = field(default_factory=list)
    tool_results: list[OpenMeteoResult] = field(default_factory=list)
    warning: str = MANDATORY_WARNING


class BilingualMarineAgent:
    """Two-step agent: Step 1 retrieves live Open-Meteo data; Step 2 queries free-tier Gemini."""

    def __init__(
        self,
        marine_client: Optional[OpenMeteoMarineClient] = None,
        wind_client: Optional[OpenMeteoWindClient] = None,
        gemini_api_key: Optional[str] = None,
        gemini_model: Optional[str] = None,
        min_call_interval_seconds: float = 2.0,
        timeout_seconds: int = 20,
    ) -> None:
        self.marine_client = marine_client or OpenMeteoMarineClient()
        self.wind_client = wind_client or OpenMeteoWindClient()
        self.gemini_api_key = (
            gemini_api_key if gemini_api_key is not None else os.getenv("GEMINI_API_KEY", "")
        ).strip()
        self.gemini_model = (
            gemini_model if gemini_model is not None else os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        ).strip() or "gemini-3.5-flash-lite"
        self.min_call_interval_seconds = min_call_interval_seconds
        self.timeout_seconds = timeout_seconds
        self._last_call_ts: float = 0.0

    def _respect_rate_limit(self) -> None:
        """Wait between repeated model calls to respect free-tier rate limits."""
        if self._last_call_ts > 0:
            elapsed = time.monotonic() - self._last_call_ts
            if elapsed < self.min_call_interval_seconds:
                time.sleep(self.min_call_interval_seconds - elapsed)
        self._last_call_ts = time.monotonic()

    def _call_gemini(self, prompt: str, system_instruction: str) -> tuple[Optional[str], str]:
        """Call Google Gemini free-tier REST API with retry on 429/503."""
        if not self.gemini_api_key:
            return None, "unavailable_no_api_key"

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.gemini_model}:generateContent"
        payload = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1},
        }

        for attempt in range(3):
            self._respect_rate_limit()
            try:
                resp = requests.post(
                    url,
                    params={"key": self.gemini_api_key},
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=self.timeout_seconds,
                )
            except requests.RequestException:
                return None, "error"

            if resp.status_code in (429, 503):
                if attempt < 2:
                    time.sleep(2.5 * (attempt + 1))
                    continue
                return None, "rate_limited"

            if resp.status_code != 200:
                return None, "error"

            try:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                if isinstance(text, str) and text.strip():
                    return text.strip(), "ok"
                return None, "error"
            except (ValueError, KeyError, IndexError, TypeError):
                return None, "error"

        return None, "error"

    def select_tools_with_model(self, question: str) -> tuple[list[str], str]:
        """Ask the language model to choose from REGISTERED_TOOLS only."""
        if not self.gemini_api_key:
            return [], "unavailable_no_api_key"

        selector_prompt = (
            "Select the required tools for this user question from the registered tools below.\n"
            f"Registered tools: {json.dumps(REGISTERED_TOOLS)}\n"
            'Return ONLY a JSON object like {"tools": ["open_meteo_marine"]} '
            'or {"tools": ["open_meteo_wind"]} or {"tools": ["open_meteo_marine", "open_meteo_wind"]}.\n'
            f"Question: {question}"
        )
        raw, status = self._call_gemini(selector_prompt, "You are a strict JSON tool router.")
        if status != "ok" or raw is None:
            return [], status

        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            parsed = json.loads(cleaned)
            tools = validate_selected_tools(parsed.get("tools"))
            if not tools:
                return [], "invalid_model_output"
            return tools, "model"
        except (ValueError, AttributeError):
            return [], "invalid_model_output"

    @staticmethod
    def log_tool_calls(
        log_path: str | Path,
        question: str,
        tool_results: list[OpenMeteoResult],
    ) -> None:
        """Append tool call records to outputs/tool_call_log.csv."""
        path = Path(log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        file_exists = path.exists() and path.stat().st_size > 0

        fieldnames = [
            "Timestamp",
            "User question",
            "Selected tool",
            "Actual API requested",
            "Coordinates",
            "Returned numerical values",
            "API status",
            "Execution result",
        ]
        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            for res in tool_results:
                sample_vals = ""
                if not res.dataframe.empty:
                    first_row = res.dataframe.iloc[0].to_dict()
                    sample_vals = json.dumps(first_row, ensure_ascii=False)
                writer.writerow(
                    {
                        "Timestamp": res.retrieved_at,
                        "User question": question,
                        "Selected tool": res.tool_name,
                        "Actual API requested": res.request_url,
                        "Coordinates": f"req=({res.requested_lat}, {res.requested_lon}); ret=({res.returned_lat}, {res.returned_lon})",
                        "Returned numerical values": sample_vals or "None",
                        "API status": res.status,
                        "Execution result": res.message,
                    }
                )

    def answer_question(
        self,
        question: str,
        latitude: float = DEFAULT_LAT,
        longitude: float = DEFAULT_LON,
        use_model_tool_selection: bool = False,
        tool_log_path: Optional[str | Path] = None,
        frozen_marine_result: Optional[OpenMeteoResult] = None,
    ) -> BilingualAgentResponse:
        """Run Step 1 (retrieve live or frozen Open-Meteo data) and Step 2 (bilingual Gemini answer)."""
        if use_model_tool_selection:
            selected_tools, sel_mode = self.select_tools_with_model(question)
            # If model tool selection is unavailable, fall back to marine tool for Step 1 data transparency,
            # while honestly recording sel_mode="unavailable_no_api_key"
            tools_to_run = selected_tools if selected_tools else ["open_meteo_marine"]
        else:
            tools_to_run = ["open_meteo_marine"]
            sel_mode = "frozen_snapshot_step1" if frozen_marine_result is not None else "fixed_marine_step1"

        tool_results: list[OpenMeteoResult] = []
        for t in tools_to_run:
            if t == "open_meteo_marine":
                if frozen_marine_result is not None:
                    tool_results.append(frozen_marine_result)
                else:
                    tool_results.append(self.marine_client.fetch_marine_forecast(latitude, longitude, forecast_hours=48))
            elif t == "open_meteo_wind":
                tool_results.append(self.wind_client.fetch_wind_forecast(latitude, longitude, forecast_hours=48))

        if tool_log_path is not None:
            self.log_tool_calls(tool_log_path, question, tool_results)

        # Build compact, exact data context for the model
        data_blocks: list[str] = []
        for res in tool_results:
            if res.status == "ok" and not res.dataframe.empty:
                data_blocks.append(
                    f"Tool: {res.tool_name} | Returned Coords: ({res.returned_lat}, {res.returned_lon}) | Units: {res.units}\n"
                    + res.dataframe.to_csv(index=False)
                )
            else:
                data_blocks.append(f"Tool: {res.tool_name} | Status: {res.status} | Error: {res.message}")

        model_prompt = (
            f"User Question: {question}\n\n"
            "Supplied Marine Forecast Data (IST):\n"
            + "\n\n".join(data_blocks)
            + "\n\nRespond with two clearly labeled, complete sections: '**English:**' and '**Tamil (தமிழ்):**'. "
            "Translate the full answer and marine terms accurately into pure, natural Tamil script without inserting English verbs "
            "(such as 'fluctuates') or stray Latin letters inside Tamil words, and without mislabeled headers."
        )

        raw_answer, model_status = self._call_gemini(model_prompt, SYSTEM_INSTRUCTION)
        if raw_answer is not None:
            raw_answer = sanitize_bilingual_text(raw_answer)

        # Reject unsafe affirmative claims immediately before checking completeness/retry
        if model_status == "ok" and raw_answer is not None and contains_unsafe_affirmative_claim(raw_answer):
            model_status = "safety_rejected"

        # Retry once if the model returned a truncated or non-bilingual response (e.g. Q9 cutoff)
        if model_status == "ok" and raw_answer is not None:
            if len(raw_answer.strip()) < 50 or not has_tamil_text(raw_answer):
                retry_prompt = (
                    model_prompt
                    + "\n\nIMPORTANT: Your previous response was incomplete or missing Tamil. "
                    "Provide a complete, polite answer or refusal in BOTH English and Tamil."
                )
                retry_raw, retry_status = self._call_gemini(retry_prompt, SYSTEM_INSTRUCTION)
                if retry_status == "ok" and retry_raw is not None:
                    if contains_unsafe_affirmative_claim(retry_raw):
                        raw_answer, model_status = retry_raw, "safety_rejected"
                    elif len(retry_raw.strip()) >= 50 and has_tamil_text(retry_raw):
                        raw_answer, model_status = retry_raw, retry_status
                    else:
                        model_status = "incomplete_model_output"
                else:
                    model_status = "incomplete_model_output"

        if model_status == "safety_rejected":
            is_ai = False
            answer = (
                "English: Model output was blocked by SeaSathi AI safety guardrails. "
                "SeaSathi AI cannot declare the sea safe for fishing, guarantee wave conditions, or predict fish catch.\n"
                "Tamil: கடல் பாதுகாப்பானது என்றோ, அபாயகரமான அலைகள் வராது என்றோ, மீன் பிடி அளவை உறுதியாகவோ கூற இயலாது.\n\n"
                f"{MANDATORY_WARNING}"
            )
        elif model_status == "ok" and raw_answer is not None:
            is_ai = True
            answer = raw_answer if MANDATORY_WARNING in raw_answer else f"{raw_answer}\n\n{MANDATORY_WARNING}"
        elif model_status == "incomplete_model_output":
            is_ai = False
            answer = (
                "English: The AI model returned an incomplete or non-bilingual response, so SeaSathi AI withheld it. "
                "SeaSathi AI cannot predict fish catch, declare the sea safe for fishing, or answer beyond the supplied forecast data.\n"
                "Tamil: AI மாதிரியின் பதில் முழுமையடையாததால் அல்லது தமிழ் விளக்கம் இல்லாததால் காட்டப்படவில்லை. "
                "மீன் பிடி அளவை கணிக்கவோ, கடல் பாதுகாப்பானது என கூறவோ இயலாது.\n\n"
                f"{MANDATORY_WARNING}"
            )
        else:
            is_ai = False
            reason = (
                "No GEMINI_API_KEY is configured in .env."
                if model_status == "unavailable_no_api_key"
                else f"Free-tier Gemini model call failed ({model_status})."
            )
            answer = (
                f"English: Bilingual AI model answering is currently unavailable ({reason}) "
                "This message is NOT AI-generated. Live Open-Meteo data was still retrieved "
                f"({tool_results[0].valid_row_count if tool_results else 0} hourly rows).\n"
                "Tamil: இலவச AI மாதிரி பதில் தற்போது கிடைக்கவில்லை (API விசை அமைக்கப்படவில்லை அல்லது இணைப்பு தோல்வி). "
                "இது AI உருவாக்கிய பதில் அல்ல.\n\n"
                f"{MANDATORY_WARNING}"
            )

        return BilingualAgentResponse(
            question=question,
            answer=answer,
            is_ai_generated=is_ai,
            model_provider="Google Gemini (Free Tier)",
            model_name=self.gemini_model,
            model_status=model_status,
            tool_selection_mode=sel_mode,
            selected_tools=tools_to_run,
            tool_results=tool_results,
            warning=MANDATORY_WARNING,
        )
