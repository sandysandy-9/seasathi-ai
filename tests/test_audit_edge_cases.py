"""Audit tests for CAP timing/UTC-IST, marine vs inland, location matching, and LLM safety."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from agent.assistant import SeaSathiAssistant
from tools.cap_client import CAPFeedClient, _format_ist, _parse_iso_dt
from tools.imd_client import IMDClient, MarineToolResult
from tools.incois_client import INCOISClient


def _mock_http(status_code: int, text: str):
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    return resp


def test_utc_to_ist_conversion_consistent():
    dt = _parse_iso_dt("2026-12-08T06:00:00Z")
    assert dt is not None
    assert _format_ist(dt) == "2026-12-08 11:30:00 IST"


def test_cap_upcoming_onset_and_missing_expiry():
    feed = '<dl><dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=UP1">Squally weather along Visakhapatnam coast</a></dd></dl>'
    xml_upcoming = """
    <cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
      <cap:identifier>UP-1</cap:identifier>
      <cap:sender>IMD-Visakhapatnam</cap:sender>
      <cap:sent>2099-01-01T00:00:00Z</cap:sent>
      <cap:info>
        <cap:event>Squally Weather</cap:event>
        <cap:onset>2099-01-02T00:00:00Z</cap:onset>
        <cap:expires>2099-01-03T00:00:00Z</cap:expires>
        <cap:area><cap:areaDesc>Visakhapatnam</cap:areaDesc></cap:area>
      </cap:info>
    </cap:alert>
    """
    session = MagicMock()
    session.get.side_effect = [_mock_http(200, feed), _mock_http(200, xml_upcoming)]
    res = CAPFeedClient(session=session).fetch_cap_alerts("North Andhra Coast")

    assert res.records[0]["timing_status"] == "upcoming"
    assert res.records[0]["onset_at"] == "2099-01-02 05:30:00 IST"

    xml_no_expiry = """
    <cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
      <cap:identifier>NOEXP-1</cap:identifier>
      <cap:sender>IMD-Chennai</cap:sender>
      <cap:sent>2099-01-01T00:00:00+05:30</cap:sent>
      <cap:info>
        <cap:event>High Wave Alert</cap:event>
        <cap:area><cap:areaDesc>Chennai</cap:areaDesc></cap:area>
      </cap:info>
    </cap:alert>
    """
    feed_ch = '<dl><dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=NE1">High Wave Alert Chennai coast</a></dd></dl>'
    session2 = MagicMock()
    session2.get.side_effect = [_mock_http(200, feed_ch), _mock_http(200, xml_no_expiry)]
    res2 = CAPFeedClient(session=session2).fetch_cap_alerts("North Tamil Nadu Coast")

    assert res2.records[0]["timing_status"] == "unknown_expiry"
    assert res2.records[0]["expires_at"] == "Expiry not specified"


def test_location_matching_word_boundaries_and_specificity():
    assert CAPFeedClient.match_location("Visakhapatnam coast", "North Andhra Coast") == "specific"
    assert CAPFeedClient.match_location("Visakhapatnam coast", "South Andhra Coast") == "none"
    assert CAPFeedClient.match_location("Nellore coast", "South Andhra Coast") == "specific"
    assert CAPFeedClient.match_location("Chennai coast", "North Tamil Nadu Coast") == "specific"
    assert CAPFeedClient.match_location("Tuticorin coast", "South Tamil Nadu Coast") == "specific"
    assert CAPFeedClient.match_location("Andhra Pradesh state", "North Andhra Coast") == "broad_state"
    # Partial word must not match
    assert CAPFeedClient.match_location("Visakhapatnamish", "North Andhra Coast") == "none"
    assert CAPFeedClient.match_location("Not specified", "North Andhra Coast") == "none"


def test_inland_unrelated_alert_distinguished_from_marine_alert():
    feed = '<dl><dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=FOG1">Dense Fog in Nellore</a></dd></dl>'
    xml_fog = """
    <cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
      <cap:identifier>FOG-1</cap:identifier>
      <cap:sender>AP-SDMA</cap:sender>
      <cap:sent>2099-01-01T06:00:00+05:30</cap:sent>
      <cap:info>
        <cap:event>Dense Fog</cap:event>
        <cap:severity>Moderate</cap:severity>
        <cap:expires>2099-01-01T12:00:00+05:30</cap:expires>
        <cap:headline>Dense fog over Nellore district</cap:headline>
        <cap:description>Reduced road visibility.</cap:description>
        <cap:area><cap:areaDesc>Nellore</cap:areaDesc></cap:area>
      </cap:info>
    </cap:alert>
    """
    session = MagicMock()
    session.get.side_effect = [_mock_http(200, feed), _mock_http(200, xml_fog)]
    cap = CAPFeedClient(session=session)
    imd = MagicMock(spec=IMDClient)
    incois = MagicMock(spec=INCOISClient)
    imd.fetch_coastal_bulletin.return_value = MarineToolResult("IMD", "https://mausam.imd.gov.in", "x", "auth_required", "401")
    imd.fetch_port_warnings.return_value = MarineToolResult("IMD Port", "https://rsmcnewdelhi.imd.gov.in", "x", "auth_required", "401")
    imd.check_marine_portal_status.return_value = MarineToolResult("IMD Portal", "https://mausam.imd.gov.in", "x", "portal_only", "ok")

    assistant = SeaSathiAssistant(imd_client=imd, incois_client=incois, cap_client=cap, llm_api_key="")
    resp = assistant.answer_question("Are there any warnings for South Andhra?", "South Andhra Coast")

    assert resp.has_active_warning is False
    assert "Non-Marine / Inland Alert" in resp.answer


def test_optional_llm_cannot_override_safety_rules():
    imd = MagicMock(spec=IMDClient)
    incois = MagicMock(spec=INCOISClient)
    cap = MagicMock(spec=CAPFeedClient)
    cap.fetch_cap_alerts.return_value = MarineToolResult("SACHET", "https://sachet.ndma.gov.in", "x", "ok", "0 alerts matched.")
    imd.fetch_coastal_bulletin.return_value = MarineToolResult("IMD", "https://mausam.imd.gov.in", "x", "auth_required", "401")
    incois.fetch_ocean_state_forecast.return_value = MarineToolResult("INCOIS", "https://incois.gov.in", "x", "portal_only", "portal")

    unsafe_llm_resp = MagicMock()
    unsafe_llm_resp.status_code = 200
    unsafe_llm_resp.json.return_value = {"choices": [{"message": {"content": "Yes, it is safe to fish today!"}}]}

    assistant = SeaSathiAssistant(imd_client=imd, incois_client=incois, cap_client=cap, llm_api_key="test-key")
    with patch("agent.assistant.requests.post", return_value=unsafe_llm_resp):
        resp = assistant.answer_question("What is the weather?", "North Andhra Coast")

    assert resp.mode == "deterministic"
    assert "safe to fish" not in resp.answer.lower()
    assert "cannot declare the sea safe for fishing" in resp.answer.lower()


def test_unsupported_question_uses_evidence_only():
    imd = MagicMock(spec=IMDClient)
    incois = MagicMock(spec=INCOISClient)
    cap = MagicMock(spec=CAPFeedClient)
    cap.fetch_cap_alerts.return_value = MarineToolResult("SACHET", "https://sachet.ndma.gov.in", "x", "ok", "0 alerts matched. Does NOT confirm safe sea conditions.")
    imd.fetch_coastal_bulletin.return_value = MarineToolResult("IMD", "https://mausam.imd.gov.in", "x", "auth_required", "401")
    incois.fetch_ocean_state_forecast.return_value = MarineToolResult("INCOIS", "https://incois.gov.in", "x", "portal_only", "portal")

    assistant = SeaSathiAssistant(imd_client=imd, incois_client=incois, cap_client=cap, llm_api_key="")
    resp = assistant.answer_question("What is the price of boat diesel today?", "North Andhra Coast")

    assert resp.mode == "deterministic"
    assert "diesel" not in resp.answer.lower()
    assert "does not confirm safe sea conditions" in resp.answer.lower()
