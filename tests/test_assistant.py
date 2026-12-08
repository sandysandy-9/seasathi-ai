"""Tests for intent routing, safety guardrails, grounding, and attribution."""

from __future__ import annotations

from unittest.mock import MagicMock

from agent.assistant import SeaSathiAssistant
from agent.intent_router import IntentRouter
from tools.cap_client import CAPFeedClient
from tools.imd_client import IMDClient, MarineToolResult
from tools.incois_client import INCOISClient
from utils.formatters import explain_bulletin_text, format_source_attribution


def _make_unavailable_assistant() -> SeaSathiAssistant:
    imd = MagicMock(spec=IMDClient)
    incois = MagicMock(spec=INCOISClient)
    cap = MagicMock(spec=CAPFeedClient)

    imd.fetch_coastal_bulletin.return_value = MarineToolResult(
        source_name="IMD Coastal Bulletin API",
        source_url="https://mausam.imd.gov.in/responsive/coastal_forecast.php",
        endpoint_url="https://api.imd.gov.in/api/v1/coastalbulletin",
        status="auth_required",
        message="Official IMD API endpoint requires an IMD API key (HTTP 401).",
        raw_error="HTTP 401",
    )
    imd.fetch_port_warnings.return_value = MarineToolResult(
        source_name="IMD Port Warning API",
        source_url="https://rsmcnewdelhi.imd.gov.in/port-warning.php",
        endpoint_url="https://api.imd.gov.in/api/v1/portwarning",
        status="auth_required",
        message="Official IMD API endpoint requires an IMD API key (HTTP 401).",
        raw_error="HTTP 401",
    )
    imd.fetch_sea_area_bulletin.return_value = MarineToolResult(
        source_name="IMD Sea Area Bulletin API",
        source_url="https://mausam.imd.gov.in/responsive/marine_forecast.php",
        endpoint_url="https://api.imd.gov.in/api/v1/seabulletin",
        status="auth_required",
        message="Official IMD API endpoint requires an IMD API key (HTTP 401).",
        raw_error="HTTP 401",
    )
    imd.check_marine_portal_status.return_value = MarineToolResult(
        source_name="IMD Marine Forecast Portal",
        source_url="https://mausam.imd.gov.in/responsive/marine_forecast.php",
        endpoint_url="https://mausam.imd.gov.in/responsive/marine_forecast.php",
        status="portal_only",
        message="Portal online.",
    )
    incois.fetch_ocean_state_forecast.return_value = MarineToolResult(
        source_name="INCOIS Ocean State Forecast (OSF)",
        source_url="https://incois.gov.in/oceanservices/osfforecast.jsp",
        endpoint_url="https://incois.gov.in/oceanservices/osfforecast.jsp",
        status="portal_only",
        message="INCOIS OSF portal is online without a public JSON API.",
    )
    cap.fetch_cap_alerts.return_value = MarineToolResult(
        source_name="NDMA SACHET CAP Alert Feed (IMD/INCOIS)",
        source_url="https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml",
        endpoint_url="https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml",
        status="unavailable",
        message="CAP feed mocked as unavailable.",
    )

    return SeaSathiAssistant(imd_client=imd, incois_client=incois, cap_client=cap, llm_api_key="")


def test_intent_router_detects_area_and_intent():
    routed = IntentRouter.route("Are there any fishermen warnings for South Andhra?", "North Andhra Coast")
    assert routed.intent == "warning_check"
    assert routed.coastal_area == "South Andhra Coast"
    assert "imd_coastal_bulletin" in routed.selected_tools


def test_missing_data_never_produces_invented_measurements():
    assistant = _make_unavailable_assistant()
    resp = assistant.answer_question("What is the expected wave condition?", "North Andhra Coast")

    assert resp.mode == "deterministic"
    assert resp.has_live_data is False
    assert "does **not** invent" in resp.answer
    # Must not fabricate wave height numbers like "2.5 m" or "15 knots"
    assert "2.5 m" not in resp.answer
    assert "15 knots" not in resp.answer
    assert "incois.gov.in" in resp.answer


def test_safety_question_never_declares_safe_to_go():
    assistant = _make_unavailable_assistant()
    resp = assistant.answer_question("Is it safe to go fishing today?", "North Tamil Nadu Coast")

    lowered = resp.answer.lower()
    assert "cannot** declare that the sea is safe" in lowered or "cannot declare the sea safe" in lowered
    assert "safe to go fishing" not in lowered.replace("cannot declare that the sea is safe for fishing", "")


def test_emergency_question_directs_to_official_authorities():
    assistant = _make_unavailable_assistant()
    resp = assistant.answer_question("Severe cyclone storm emergency near our boat!", "South Tamil Nadu Coast")

    assert resp.routed.intent == "emergency"
    assert "1554" in resp.answer
    assert "112" in resp.answer
    assert "mausam.imd.gov.in" in resp.answer
    assert "incois.gov.in" in resp.answer


def test_active_warning_distinguished_from_ordinary_forecast():
    imd = MagicMock(spec=IMDClient)
    incois = MagicMock(spec=INCOISClient)

    imd.fetch_coastal_bulletin.return_value = MarineToolResult(
        source_name="IMD Coastal Bulletin API",
        source_url="https://mausam.imd.gov.in/responsive/coastal_forecast.php",
        endpoint_url="https://api.imd.gov.in/api/v1/coastalbulletin",
        status="ok",
        message="OK",
        issued_at="2026-12-08 10:00:00",
        valid_from="2026-12-08 10:00:00",
        validity_hours="12",
        records=[
            {
                "area": "North Andhra coast",
                "issued_by": "CWC VISAKHAPATNAM",
                "observation_date": "2026-12-08",
                "valid_from": "2026-12-08 10:00:00",
                "validity_hours": "12",
                "warning": "Squally weather with wind speed 45-55 kmph",
                "wind": "North Easterly, 20 - 25 Knots",
                "weather": "Thunderstorm",
                "visibility": "Moderate",
                "sea_condition": "Rough",
                "port_signal": "LC-III",
                "update_time": "2026-12-08 10:00:00",
            }
        ],
    )
    imd.fetch_port_warnings.return_value = MarineToolResult(
        source_name="IMD Port Warning API",
        source_url="https://rsmcnewdelhi.imd.gov.in/port-warning.php",
        endpoint_url="https://api.imd.gov.in/api/v1/portwarning",
        status="no_matching_area",
        message="None",
    )
    imd.check_marine_portal_status.return_value = MarineToolResult(
        source_name="IMD Marine Forecast Portal",
        source_url="https://mausam.imd.gov.in/responsive/marine_forecast.php",
        endpoint_url="https://mausam.imd.gov.in/responsive/marine_forecast.php",
        status="portal_only",
        message="Online",
    )
    cap = MagicMock(spec=CAPFeedClient)
    cap.fetch_cap_alerts.return_value = MarineToolResult(
        source_name="NDMA SACHET CAP Alert Feed (IMD/INCOIS)",
        source_url="https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml",
        endpoint_url="https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml",
        status="ok",
        message="0 alerts matched.",
        records=[],
    )

    assistant = SeaSathiAssistant(imd_client=imd, incois_client=incois, cap_client=cap, llm_api_key="")
    resp = assistant.answer_question("What are the latest sea warnings for North Andhra coast?", "North Andhra Coast")

    assert resp.has_live_data is True
    assert resp.has_active_warning is True
    assert "ACTIVE OFFICIAL WARNING" in resp.answer
    assert "1554" in resp.answer

    attribution = format_source_attribution(resp.tool_results)
    imd_row = next(row for row in attribution if row["Source"] == "IMD Coastal Bulletin API")
    assert imd_row["Issued / Updated"] == "2026-12-08 10:00:00"
    assert imd_row["Retrieved At"].endswith("IST")


def test_explain_bulletin_text_parses_terms():
    sample = (
        "Valid From: 2026-12-08 10:00:00\n"
        "TTT Warning: NIL\n"
        "Wind: South Westerly, 10 - 15 Knots\n"
        "Sea Condition: Smooth to Slight\n"
    )
    explained = explain_bulletin_text(sample)
    assert "Knots" in explained
    assert "Smooth" in explained
    assert "NIL" in explained
