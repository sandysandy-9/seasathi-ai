"""Intent and coastal-area router for SeaSathi AI."""

from __future__ import annotations

from dataclasses import dataclass

from tools.imd_client import COASTAL_AREA_ALIASES, SUPPORTED_COASTAL_AREAS


@dataclass(frozen=True)
class RoutedQuery:
    """Result of intent classification and tool selection."""

    intent: str
    coastal_area: str
    selected_tools: list[str]
    has_pasted_bulletin: bool


EMERGENCY_KEYWORDS = (
    "emergency",
    "distress",
    "rescue",
    "capsized",
    "stranded",
    "sos",
    "cyclone",
    "storm surge",
    "severe weather",
    "danger",
)

SAFETY_KEYWORDS = (
    "safe to go",
    "safe for fishing",
    "is it safe",
    "can i go",
    "should i go",
    "can we fish",
    "go out to sea",
    "venture into",
)

WARNING_KEYWORDS = (
    "warning",
    "warnings",
    "alert",
    "alerts",
    "fishermen warning",
    "port warning",
    "signal",
    "advisory",
)

WAVE_KEYWORDS = (
    "wave",
    "waves",
    "swell",
    "sea condition",
    "sea state",
    "rough",
    "tide",
    "current",
    "wind",
)

EXPLAIN_KEYWORDS = (
    "explain",
    "simple language",
    "what does",
    "meaning",
    "translate",
    "bulletin",
)


class IntentRouter:
    """Deterministic intent detector and tool selector."""

    @staticmethod
    def detect_coastal_area(question: str, default_area: str) -> str:
        """Detect if the user named a coastal area in the question; otherwise use default_area."""
        lowered = question.lower().replace("tamilnadu", "tamil nadu")
        for area, aliases in COASTAL_AREA_ALIASES.items():
            if area.lower() in lowered or any(alias in lowered for alias in aliases):
                return area
        return default_area if default_area in SUPPORTED_COASTAL_AREAS else SUPPORTED_COASTAL_AREAS[0]

    @staticmethod
    def detect_intent(question: str) -> tuple[str, bool]:
        """Classify the user's question into one of the supported marine intents."""
        lowered = question.lower().strip()
        has_pasted_bulletin = len(question) > 120 and any(
            marker in lowered for marker in ("valid from", "sea condition", "issued by", "ttt warning", "knots")
        )

        if any(kw in lowered for kw in EMERGENCY_KEYWORDS):
            return "emergency", has_pasted_bulletin
        if any(kw in lowered for kw in SAFETY_KEYWORDS):
            return "safety_decision", has_pasted_bulletin
        if has_pasted_bulletin or any(kw in lowered for kw in EXPLAIN_KEYWORDS):
            return "bulletin_explain", has_pasted_bulletin
        if any(kw in lowered for kw in WARNING_KEYWORDS):
            return "warning_check", has_pasted_bulletin
        if any(kw in lowered for kw in WAVE_KEYWORDS):
            return "wave_sea_state", has_pasted_bulletin
        return "general_forecast", has_pasted_bulletin

    @classmethod
    def route(cls, question: str, default_area: str) -> RoutedQuery:
        """Route a user question to an intent, coastal area, and ordered tool list."""
        coastal_area = cls.detect_coastal_area(question, default_area)
        intent, has_pasted = cls.detect_intent(question)

        tool_map: dict[str, list[str]] = {
            "emergency": ["cap_alerts", "imd_coastal_bulletin", "imd_port_warning", "incois_osf"],
            "safety_decision": ["cap_alerts", "imd_coastal_bulletin", "imd_port_warning", "incois_osf"],
            "warning_check": ["cap_alerts", "imd_coastal_bulletin", "imd_port_warning", "imd_portal"],
            "wave_sea_state": ["incois_osf", "cap_alerts", "imd_coastal_bulletin", "imd_sea_bulletin"],
            "bulletin_explain": ["imd_coastal_bulletin"] if not has_pasted else [],
            "general_forecast": ["cap_alerts", "imd_coastal_bulletin", "incois_osf"],
        }

        return RoutedQuery(
            intent=intent,
            coastal_area=coastal_area,
            selected_tools=tool_map.get(intent, ["imd_coastal_bulletin", "incois_osf"]),
            has_pasted_bulletin=has_pasted,
        )
