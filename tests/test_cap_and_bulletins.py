"""Tests for NDMA SACHET CAP client, pasted-bulletin workflow, and data-status mapping."""

from __future__ import annotations

from unittest.mock import MagicMock

import requests

from agent.assistant import SeaSathiAssistant
from tools.cap_client import CAPFeedClient
from tools.imd_client import IMDClient
from tools.incois_client import INCOISClient
from utils.formatters import map_status_label, parse_pasted_bulletin


def _mock_http(status_code: int, text: str):
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    return resp


SAMPLE_FEED_HTML = """
<html><body><dl>
<dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=1001">
Squally weather with wind 45-55 kmph likely along North Andhra Pradesh coast
</a></dd>
<dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=1002">
Dense fog likely over Amritsar
</a></dd>
</dl></body></html>
"""

SAMPLE_CAP_XML_ACTIVE = """
<cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
  <cap:identifier>IN-1001</cap:identifier>
  <cap:sender>IMD-Visakhapatnam</cap:sender>
  <cap:sent>2099-01-01T10:00:00+05:30</cap:sent>
  <cap:info>
    <cap:event>Squally Weather</cap:event>
    <cap:severity>Moderate</cap:severity>
    <cap:effective>2099-01-01T10:00:00+05:30</cap:effective>
    <cap:expires>2099-01-02T10:00:00+05:30</cap:expires>
    <cap:headline>Squally weather along North Andhra Pradesh coast</cap:headline>
    <cap:description>Wind speed 45-55 kmph gusting to 65 kmph.</cap:description>
    <cap:area><cap:areaDesc>Visakhapatnam, Srikakulam</cap:areaDesc></cap:area>
  </cap:info>
</cap:alert>
"""

SAMPLE_CAP_XML_EXPIRED_MISSING_FIELDS = """
<cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
  <cap:identifier>IN-OLD-1</cap:identifier>
  <cap:sent>2023-03-28T10:00:00+05:30</cap:sent>
  <cap:info>
    <cap:event>High Wave Alert</cap:event>
    <cap:expires>2023-03-29T10:00:00+05:30</cap:expires>
    <cap:area></cap:area>
  </cap:info>
</cap:alert>
"""


def test_cap_client_retrieves_and_parses_matching_alert():
    session = MagicMock()
    session.get.side_effect = [
        _mock_http(200, SAMPLE_FEED_HTML),
        _mock_http(200, SAMPLE_CAP_XML_ACTIVE),
    ]
    client = CAPFeedClient(session=session)
    res = client.fetch_cap_alerts("North Andhra Coast")

    assert res.status == "ok"
    assert res.is_stale is False
    assert len(res.records) == 1
    assert res.records[0]["event"] == "Squally Weather"
    assert res.records[0]["sender"] == "IMD-Visakhapatnam"
    assert "FetchXMLFile?identifier=1001" in res.source_url
    assert res.retrieved_at.endswith("IST")


def test_cap_client_flags_expired_data_and_missing_fields():
    session = MagicMock()
    session.get.side_effect = [
        _mock_http(200, SAMPLE_FEED_HTML),
        _mock_http(200, SAMPLE_CAP_XML_EXPIRED_MISSING_FIELDS),
    ]
    client = CAPFeedClient(session=session)
    res = client.fetch_cap_alerts("North Andhra Coast")

    assert res.status == "ok"
    assert res.is_stale is True
    assert res.records[0]["expired"] is True
    assert res.records[0]["sender"] == "Not specified"
    assert res.records[0]["area"] == "Not specified"


def test_cap_client_incorrect_or_unmatched_location():
    session = MagicMock()
    session.get.return_value = _mock_http(200, SAMPLE_FEED_HTML)
    client = CAPFeedClient(session=session)
    res = client.fetch_cap_alerts("Unknown Atlantis Coast")

    assert res.status == "ok"
    assert res.records == []
    assert "0 active or matching alerts found" in res.message
    assert "does NOT confirm safe sea conditions" in res.message


def test_cap_client_malformed_and_network_error():
    session_bad = MagicMock()
    session_bad.get.return_value = _mock_http(200, "<html>no alerts here</html>")
    res_bad = CAPFeedClient(session=session_bad).fetch_cap_alerts("North Andhra Coast")
    assert res_bad.status == "malformed"

    session_err = MagicMock()
    session_err.get.side_effect = requests.ConnectionError("Network down")
    res_err = CAPFeedClient(session=session_err).fetch_cap_alerts("North Andhra Coast")
    assert res_err.status == "unavailable"


def test_pasted_bulletin_valid_and_never_safe_to_go():
    bulletin = (
        "Layer: North Andhra coast\n"
        "Issued By: CWC VISAKHAPATNAM\n"
        "Valid From: 2026-12-08 10:00:00\n"
        "TTT Warning: NIL\n"
        "Wind: North Easterly, 10 - 15 Knots\n"
        "Sea Condition: Smooth to Slight\n"
    )
    assistant = SeaSathiAssistant(
        imd_client=MagicMock(spec=IMDClient),
        incois_client=MagicMock(spec=INCOISClient),
        cap_client=MagicMock(spec=CAPFeedClient),
        llm_api_key="",
    )
    resp = assistant.process_pasted_bulletin(bulletin, "IMD Marine Forecast / Coastal Bulletin", "North Andhra Coast")

    assert resp.has_live_data is False
    assert resp.tool_results[0].status == "user_provided"
    assert "not** automatically retrieved live data" in resp.answer.lower()
    assert "Original Pasted Bulletin" in resp.answer
    assert "cannot declare the sea safe for fishing" in resp.answer.lower()


def test_invalid_bulletin_rejected_cleanly():
    parsed_empty = parse_pasted_bulletin("   ", "IMD")
    assert parsed_empty["is_valid"] is False

    parsed_gibberish = parse_pasted_bulletin("hello how are you today", "IMD")
    assert parsed_gibberish["is_valid"] is False
    assert "Invalid or Unrecognized Bulletin" in parsed_gibberish["summary_markdown"]


def test_data_status_labels_cover_all_five_states():
    assert map_status_label("ok") == "Live data retrieved"
    assert map_status_label("portal_only") == "Official portal only"
    assert map_status_label("auth_required") == "Authentication required"
    assert map_status_label("user_provided") == "User-provided bulletin"
    assert map_status_label("unavailable") == "Data unavailable"
    assert map_status_label("malformed") == "Data unavailable"
