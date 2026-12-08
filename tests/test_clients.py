"""Tests for IMD and INCOIS official marine clients."""

from __future__ import annotations

from unittest.mock import MagicMock

import requests

from tools.imd_client import IMDClient
from tools.incois_client import INCOISClient


def _mock_response(status_code: int, json_data=None, text_data: str = "", json_error: bool = False):
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text_data
    if json_error:
        resp.json.side_effect = ValueError("Invalid JSON")
    else:
        resp.json.return_value = json_data
    return resp


def test_imd_coastal_bulletin_valid_and_area_normalization():
    session = MagicMock()
    session.get.return_value = _mock_response(
        200,
        json_data=[
            {
                "Id": "108",
                "Date of Observation": "2026-12-08",
                "Layer": "South Tamilnadu coast",
                "Issued by": "ACWC CHENNAI",
                "Valid From": "2026-12-08 10:00:00",
                "Validity": "12",
                "TTT Warning": "NIL",
                "Wind": "South Westerly, 10 - 15 Knots",
                "Synoptic Situation": "NIL",
                "Weather": "Isolated Rain",
                "Visibility": "Good",
                "Sea Condition": "Smooth to Slight",
                "Port Signal": "NIL at all Ports",
                "Update Time": "2026-12-08 10:30:00",
            },
            {
                "Id": "109",
                "Layer": "North Andhra coast",
                "Issued by": "CWC VISAKHAPATNAM",
                "Valid From": "2026-12-08 10:00:00",
                "Validity": "12",
                "TTT Warning": "Squally weather with wind speed 40-50 kmph",
                "Wind": "North Easterly, 20 - 25 Knots",
                "Weather": "Scattered Rain",
                "Visibility": "Moderate",
                "Sea Condition": "Rough",
                "Port Signal": "LC-III",
                "Update Time": "2026-12-08 10:30:00",
            },
        ],
    )

    client = IMDClient(api_key="dummy-key", session=session)
    res = client.fetch_coastal_bulletin("South Tamil Nadu Coast")

    assert res.status == "ok"
    assert len(res.records) == 1
    assert res.records[0]["area"] == "South Tamilnadu coast"
    assert res.records[0]["sea_condition"] == "Smooth to Slight"
    assert res.issued_at == "2026-12-08 10:30:00"
    assert res.valid_from == "2026-12-08 10:00:00"
    assert res.validity_hours == "12"
    assert res.retrieved_at.endswith("IST")


def test_imd_auth_required_returns_no_fabricated_data():
    session = MagicMock()
    session.get.return_value = _mock_response(401, json_data={"error": "API key missing"})

    client = IMDClient(api_key="", session=session)
    res = client.fetch_coastal_bulletin("North Andhra Coast")

    assert res.status == "auth_required"
    assert res.records == []
    assert "API key missing" in res.message
    assert "mausam.imd.gov.in" in res.source_url


def test_imd_malformed_json_handled_cleanly():
    session = MagicMock()
    session.get.return_value = _mock_response(200, json_error=True)

    client = IMDClient(api_key="dummy-key", session=session)
    res = client.fetch_coastal_bulletin("North Andhra Coast")

    assert res.status == "malformed"
    assert res.records == []
    assert "malformed" in res.message.lower()


def test_imd_unexpected_payload_type_handled_cleanly():
    session = MagicMock()
    session.get.return_value = _mock_response(200, json_data={"unexpected": "string"})

    client = IMDClient(api_key="dummy-key", session=session)
    res = client.fetch_coastal_bulletin("North Andhra Coast")

    assert res.status == "malformed"
    assert res.records == []


def test_imd_network_unavailable_handled_cleanly():
    session = MagicMock()
    session.get.side_effect = requests.Timeout("Connection timed out")

    client = IMDClient(api_key="dummy-key", session=session)
    res = client.fetch_port_warnings("South Andhra Coast")

    assert res.status == "unavailable"
    assert res.records == []
    assert "timed out" in (res.raw_error or "").lower()


def test_imd_stale_timestamp_flagged():
    session = MagicMock()
    session.get.return_value = _mock_response(
        200,
        json_data=[
            {
                "Layer": "North Andhra coast",
                "Valid From": "2023-03-28 21:00:00",
                "Update Time": "2023-03-28 20:40:07",
                "Sea Condition": "Smooth",
            }
        ],
    )

    client = IMDClient(api_key="dummy-key", session=session)
    res = client.fetch_coastal_bulletin("North Andhra Coast")

    assert res.status == "ok"
    assert res.is_stale is True


def test_incois_portal_only_and_unavailable():
    session = MagicMock()
    session.get.return_value = _mock_response(200, text_data="<html><title>INCOIS - OSF</title></html>")
    client = INCOISClient(session=session)
    res = client.fetch_ocean_state_forecast("North Andhra Coast")

    assert res.status == "portal_only"
    assert res.records == []
    assert "incois.gov.in" in res.source_url

    session_err = MagicMock()
    session_err.get.side_effect = requests.ConnectionError("DNS failure")
    client_err = INCOISClient(session=session_err)
    res_err = client_err.fetch_ocean_state_forecast("North Andhra Coast")

    assert res_err.status == "unavailable"
    assert res_err.records == []
