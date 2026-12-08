"""Plain-language marine term explanations and bulletin formatters."""

from __future__ import annotations

import re
from typing import Any, Optional

from tools.imd_client import MarineToolResult

MARINE_GLOSSARY: dict[str, str] = {
    "knots": "Wind speed unit. 1 knot is about 1.85 km/h (so 15–20 knots is roughly 28–37 km/h).",
    "smooth": "Very calm sea surface with tiny ripples.",
    "slight": "Small waves; generally mild surface movement.",
    "moderate": "Noticeable waves with frequent whitecaps.",
    "rough": "Large waves with many whitecaps and spray; risky for small boats.",
    "very rough": "High, steep waves with heavy spray; hazardous for fishing boats.",
    "squally weather": "Sudden, strong bursts of wind often accompanied by rain or thunderstorms.",
    "synoptic situation": "The big-picture weather pattern over the sea (such as low pressure or seasonal winds).",
    "ttt warning": "IMD's official Thunderstorm / Squall / Severe Weather warning field in marine bulletins.",
    "port signal": "Official warning flag/signal hoisted at ports to alert vessels about rough weather or cyclones.",
    "significant wave height": "The average height of the highest one-third of waves; individual waves can be higher.",
    "swell": "Long, rolling waves that travel from distant storms or winds.",
    "visibility": "How far you can see across the water; rain or fog can reduce visibility.",
}

WARNING_NONE_VALUES = {"", "nil", "none", "no warning", "na", "n/a", "-"}


def is_active_warning(warning_text: Any) -> bool:
    """Return True if a warning field contains an active official warning."""
    if warning_text is None:
        return False
    cleaned = str(warning_text).strip().lower()
    return cleaned not in WARNING_NONE_VALUES


def explain_marine_terms_in_text(text: str) -> list[str]:
    """Return plain-language explanations for technical marine terms found in text."""
    lowered = text.lower()
    notes: list[str] = []
    for term, explanation in MARINE_GLOSSARY.items():
        if re.search(rf"\b{re.escape(term)}\b", lowered):
            notes.append(f"**{term.title()}**: {explanation}")
    return notes


def explain_bulletin_text(raw_text: str, source_label: Optional[str] = None) -> str:
    """Translate a marine bulletin or weather snippet into simple language without inventing facts."""
    parsed = parse_pasted_bulletin(raw_text, source_label=source_label)
    return parsed["summary_markdown"]


def parse_pasted_bulletin(raw_text: str, source_label: Optional[str] = None) -> dict[str, Any]:
    """Validate and extract structured fields from a user-pasted official bulletin.

    Clearly distinguishes user-provided text from automatically retrieved live data.
    """
    cleaned = " ".join(raw_text.strip().split())
    declared_source = (source_label or "User-pasted bulletin").strip()

    if not cleaned:
        return {
            "is_valid": False,
            "is_user_provided": True,
            "source_label": declared_source,
            "original_text": raw_text,
            "extracted_fields": {},
            "summary_markdown": (
                "No bulletin text was provided to explain. "
                "Paste an official IMD or INCOIS bulletin to get a plain-language summary."
            ),
        }

    # Check if input looks like a marine/weather bulletin rather than random or unrelated text
    bulletin_markers = (
        "wind",
        "sea",
        "wave",
        "swell",
        "warning",
        "valid",
        "issued",
        "weather",
        "visibility",
        "port",
        "knots",
        "kmph",
        "coast",
        "bay",
        "arabian",
        "squally",
        "thunderstorm",
        "rain",
        "cyclone",
        "nil",
    )
    lowered = cleaned.lower()
    marker_hits = sum(1 for m in bulletin_markers if m in lowered)
    if len(cleaned) < 20 or marker_hits == 0:
        return {
            "is_valid": False,
            "is_user_provided": True,
            "source_label": declared_source,
            "original_text": raw_text,
            "extracted_fields": {},
            "summary_markdown": (
                "### Invalid or Unrecognized Bulletin\n"
                "The pasted text does not appear to be a valid IMD or INCOIS marine bulletin "
                "(no marine weather, wind, wave, warning, or validity fields were found). "
                "Please paste the complete text from an official IMD or INCOIS bulletin."
            ),
        }

    extracted: dict[str, str] = {}
    lines: list[str] = [
        "### Plain-Language Bulletin Breakdown",
        f"- **Data Origin:** User-provided bulletin (`{declared_source}`) — **not** automatically retrieved live data.",
    ]

    area_match = re.search(r"(?:Layer|Area|Coast)\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if area_match:
        extracted["location"] = area_match.group(1).strip()
        lines.append(f"- **Location / Coast:** {extracted['location']}")

    issued_match = re.search(r"(?:Issued\s*By|Update\s*Time|Date\s*of\s*Issue)\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if issued_match:
        extracted["issued"] = issued_match.group(1).strip()
        lines.append(f"- **Issued / Updated:** {extracted['issued']}")

    warning_match = re.search(r"(?:TTT\s*Warning|Warning)\s*[:\-]\s*([^.;\n]+)", raw_text, re.IGNORECASE)
    if warning_match:
        w_val = warning_match.group(1).strip()
        extracted["warning"] = w_val
        if is_active_warning(w_val):
            lines.append(f"- **Active Warning Noted:** `{w_val}` — Treat this as an official alert and follow port/fisheries instructions.")
        else:
            lines.append("- **Warning Field**: Marked as `NIL` / no active warning in the pasted text (ordinary forecast).")

    wind_match = re.search(r"Wind\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if wind_match:
        extracted["wind"] = wind_match.group(1).strip()
        lines.append(f"- **Wind**: {extracted['wind']}")

    sea_match = re.search(r"Sea\s*Condition\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if sea_match:
        extracted["sea_condition"] = sea_match.group(1).strip()
        lines.append(f"- **Sea Condition**: {extracted['sea_condition']}")

    wave_match = re.search(r"(?:Significant\s*Wave\s*Height|Wave\s*Height)\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if wave_match:
        extracted["wave_height"] = wave_match.group(1).strip()
        lines.append(f"- **Wave Height**: {extracted['wave_height']}")

    weather_match = re.search(r"Weather\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if weather_match:
        extracted["weather"] = weather_match.group(1).strip()
        lines.append(f"- **Weather**: {extracted['weather']}")

    valid_match = re.search(r"Valid\s*(?:From|Period|Till|Until)\s*[:\-]\s*([^\n;]+)", raw_text, re.IGNORECASE)
    if valid_match:
        extracted["valid_from"] = valid_match.group(1).strip()
        lines.append(f"- **Forecast Period / Valid From**: {extracted['valid_from']}")

    term_notes = explain_marine_terms_in_text(raw_text)
    if term_notes:
        lines.append("\n**What the technical terms mean:**")
        for note in term_notes:
            lines.append(f"- {note}")

    return {
        "is_valid": True,
        "is_user_provided": True,
        "source_label": declared_source,
        "original_text": raw_text,
        "extracted_fields": extracted,
        "summary_markdown": "\n".join(lines),
    }


STATUS_DISPLAY_MAP: dict[str, str] = {
    "ok": "Live data retrieved",
    "portal_only": "Official portal only",
    "auth_required": "Authentication required",
    "user_provided": "User-provided bulletin",
    "unavailable": "Data unavailable",
    "malformed": "Data unavailable",
    "no_matching_area": "Data unavailable",
}


def map_status_label(status: str) -> str:
    """Map an internal tool status code to the standard UI data-status category."""
    return STATUS_DISPLAY_MAP.get(status, "Data unavailable")


def format_source_attribution(results: list[MarineToolResult]) -> list[dict[str, str]]:
    """Build structured metadata rows for UI display and transparency."""
    rows: list[dict[str, str]] = []
    for res in results:
        rows.append(
            {
                "Source": res.source_name,
                "Data Status": map_status_label(res.status),
                "Detail": res.status,
                "Issued / Updated": res.issued_at or "Not available",
                "Valid From": res.valid_from or "Not available",
                "Validity (hrs)": res.validity_hours or "Not available",
                "Retrieved At": res.retrieved_at,
                "Stale / Expired": "Yes" if res.is_stale else "No",
                "Official Link": res.source_url,
            }
        )
    return rows
