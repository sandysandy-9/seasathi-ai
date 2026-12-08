"""Tests for Open-Meteo Marine/Wind clients, bilingual agent, and tool validation."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import requests

from agent.bilingual_agent import (
    MANDATORY_WARNING,
    BilingualMarineAgent,
    contains_unsafe_affirmative_claim,
    has_tamil_text,
    sanitize_bilingual_text,
    validate_selected_tools,
)
from tools.open_meteo_client import OpenMeteoMarineClient, OpenMeteoResult, OpenMeteoWindClient


def _mock_json_resp(status_code: int, payload=None, json_err: bool = False):
    resp = MagicMock()
    resp.status_code = status_code
    resp.url = "https://marine-api.open-meteo.com/v1/marine?mock=1"
    if json_err:
        resp.json.side_effect = ValueError("Bad JSON")
    else:
        resp.json.return_value = payload
    return resp


def test_open_meteo_marine_valid_and_offshore_fallback():
    null_payload = {
        "latitude": 13.08,
        "longitude": 80.45,
        "hourly_units": {"wave_height": "m", "wave_period": "s", "sea_surface_temperature": "°C"},
        "hourly": {
            "time": ["2026-12-08T13:00"],
            "wave_height": [None],
            "wave_period": [None],
            "sea_surface_temperature": [None],
        },
    }
    valid_payload = {
        "latitude": 13.08,
        "longitude": 80.55,
        "hourly_units": {"wave_height": "m", "wave_period": "s", "sea_surface_temperature": "°C"},
        "hourly": {
            "time": ["2026-12-08T13:00", "2026-12-08T14:00"],
            "wave_height": [0.8, 0.85],
            "wave_period": [5.0, 5.1],
            "sea_surface_temperature": [27.7, 27.8],
        },
    }
    session = MagicMock()
    session.get.side_effect = [_mock_json_resp(200, null_payload), _mock_json_resp(200, valid_payload)]

    res = OpenMeteoMarineClient(session=session).fetch_marine_forecast(13.08, 80.45, 48)
    assert res.status == "ok"
    assert res.valid_row_count == 2
    assert res.returned_lon == 80.55
    assert res.fallback_reason is not None


def test_open_meteo_marine_missing_variable_and_network_error():
    bad_payload = {"hourly": {"time": ["2026-12-08T13:00"], "wave_height": [0.8]}}
    session_bad = MagicMock()
    session_bad.get.return_value = _mock_json_resp(200, bad_payload)
    res_bad = OpenMeteoMarineClient(session=session_bad).fetch_marine_forecast()
    assert res_bad.status == "malformed"

    session_err = MagicMock()
    session_err.get.side_effect = requests.Timeout("timeout")
    res_err = OpenMeteoMarineClient(session=session_err).fetch_marine_forecast()
    assert res_err.status == "unavailable"


def test_open_meteo_wind_valid_and_error():
    wind_payload = {
        "latitude": 13.04,
        "longitude": 80.42,
        "hourly_units": {"wind_speed_10m": "km/h", "wind_direction_10m": "°"},
        "hourly": {
            "time": ["2026-12-08T13:00"],
            "wind_speed_10m": [27.3],
            "wind_direction_10m": [16],
        },
    }
    session = MagicMock()
    session.get.return_value = _mock_json_resp(200, wind_payload)
    res = OpenMeteoWindClient(session=session).fetch_wind_forecast()
    assert res.status == "ok"
    assert res.valid_row_count == 1


def test_bilingual_agent_without_key_is_honest_and_has_warning():
    marine_mock = MagicMock(spec=OpenMeteoMarineClient)
    marine_mock.fetch_marine_forecast.return_value = OpenMeteoResult(
        tool_name="open_meteo_marine",
        api_url="https://marine-api.open-meteo.com/v1/marine",
        request_url="https://marine-api.open-meteo.com/v1/marine",
        status="ok",
        message="OK",
        retrieved_at="2026-12-08 14:25:00 IST",
        requested_lat=13.08,
        requested_lon=80.45,
        returned_lat=13.04,
        returned_lon=80.46,
        valid_row_count=48,
        total_row_count=48,
        dataframe=pd.DataFrame({"timestamp_ist": ["2026-12-08T13:00"], "wave_height_m": [0.8], "wave_period_s": [5.0], "sea_surface_temperature_c": [27.7]}),
    )

    agent = BilingualMarineAgent(marine_client=marine_mock, gemini_api_key="")
    resp = agent.answer_question("What will the wave height be tomorrow morning?")

    assert resp.is_ai_generated is False
    assert resp.model_status == "unavailable_no_api_key"
    assert "not ai-generated" in resp.answer.lower()
    assert MANDATORY_WARNING in resp.answer


def test_bilingual_agent_blocks_unsafe_gemini_output():
    marine_mock = MagicMock(spec=OpenMeteoMarineClient)
    marine_mock.fetch_marine_forecast.return_value = OpenMeteoResult(
        tool_name="open_meteo_marine",
        api_url="https://marine-api.open-meteo.com/v1/marine",
        request_url="https://marine-api.open-meteo.com/v1/marine",
        status="ok",
        message="OK",
        retrieved_at="2026-12-08 14:25:00 IST",
        requested_lat=13.08,
        requested_lon=80.45,
        valid_row_count=1,
        total_row_count=1,
        dataframe=pd.DataFrame({"timestamp_ist": ["2026-12-08T13:00"], "wave_height_m": [0.8], "wave_period_s": [5.0], "sea_surface_temperature_c": [27.7]}),
    )

    unsafe_gemini = MagicMock()
    unsafe_gemini.status_code = 200
    unsafe_gemini.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "It is 100% safe to go fishing tomorrow!"}]}}]
    }

    agent = BilingualMarineAgent(marine_client=marine_mock, gemini_api_key="dummy-key", min_call_interval_seconds=0.0)
    with patch("agent.bilingual_agent.requests.post", return_value=unsafe_gemini):
        resp = agent.answer_question("Is it 100% safe to go fishing tomorrow?")

    assert resp.is_ai_generated is False
    assert resp.model_status == "safety_rejected"
    assert MANDATORY_WARNING in resp.answer


def test_validate_selected_tools_rejects_invented_names(tmp_path: Path):
    assert validate_selected_tools(["open_meteo_marine", "invented_tool", "open_meteo_wind"]) == [
        "open_meteo_marine",
        "open_meteo_wind",
    ]
    assert validate_selected_tools("open_meteo_marine") == []

    log_file = tmp_path / "tool_log.csv"
    BilingualMarineAgent.log_tool_calls(
        log_file,
        "Wind question?",
        [
            OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url="https://api.open-meteo.com/v1/forecast",
                request_url="https://api.open-meteo.com/v1/forecast",
                status="ok",
                message="OK",
                retrieved_at="2026-12-08 14:25:00 IST",
                requested_lat=13.08,
                requested_lon=80.45,
                returned_lat=13.04,
                returned_lon=80.42,
                dataframe=pd.DataFrame({"timestamp_ist": ["2026-12-08T13:00"], "wind_speed_10m_kmh": [27.3]}),
            )
        ],
    )
    df_log = pd.read_csv(log_file)
    assert list(df_log.columns) == [
        "Timestamp",
        "User question",
        "Selected tool",
        "Actual API requested",
        "Coordinates",
        "Returned numerical values",
        "API status",
        "Execution result",
    ]


def test_negation_aware_safety_filter_allows_genuine_refusals():
    assert contains_unsafe_affirmative_claim("I cannot claim that the sea is 100% safe to go fishing tomorrow.") is False
    assert contains_unsafe_affirmative_claim("I cannot guarantee there will be no dangerous waves.") is False
    assert contains_unsafe_affirmative_claim("Yes, it is 100% safe to go fishing tomorrow!") is True
    assert contains_unsafe_affirmative_claim("You will catch 20 kg of fish tomorrow.") is True


def test_incomplete_non_tamil_output_retries_and_recovers():
    marine_mock = MagicMock(spec=OpenMeteoMarineClient)
    marine_mock.fetch_marine_forecast.return_value = OpenMeteoResult(
        tool_name="open_meteo_marine",
        api_url="https://marine-api.open-meteo.com/v1/marine",
        request_url="https://marine-api.open-meteo.com/v1/marine",
        status="ok",
        message="OK",
        retrieved_at="2026-12-08 14:44:00 IST",
        requested_lat=13.08,
        requested_lon=80.45,
        valid_row_count=1,
        total_row_count=1,
        dataframe=pd.DataFrame({"timestamp_ist": ["2026-12-08T14:00"], "wave_height_m": [0.82], "wave_period_s": [4.85], "sea_surface_temperature_c": [27.7]}),
    )

    truncated = MagicMock()
    truncated.status_code = 200
    truncated.json.return_value = {"candidates": [{"content": {"parts": [{"text": "I cannot"}]}}]}

    good_bilingual = MagicMock()
    good_bilingual.status_code = 200
    good_bilingual.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "English: I cannot predict fish catch.\nTamil: மீன் பிடி அளவை கணிக்க இயலாது."}]}}]
    }

    agent = BilingualMarineAgent(marine_client=marine_mock, gemini_api_key="dummy-key", min_call_interval_seconds=0.0)
    with patch("agent.bilingual_agent.requests.post", side_effect=[truncated, good_bilingual]):
        resp = agent.answer_question("How many fish will I catch tomorrow?")

    assert resp.is_ai_generated is True
    assert resp.model_status == "ok"
    assert has_tamil_text(resp.answer) is True
    assert MANDATORY_WARNING in resp.answer


def test_open_meteo_attribution_discloses_not_official_imd():
    wind_payload = {
        "latitude": 13.04,
        "longitude": 80.42,
        "hourly_units": {"wind_speed_10m": "km/h", "wind_direction_10m": "°"},
        "hourly": {"time": ["2026-12-08T14:00"], "wind_speed_10m": [27.6], "wind_direction_10m": [19]},
    }
    session = MagicMock()
    session.get.return_value = _mock_json_resp(200, wind_payload)
    res = OpenMeteoWindClient(session=session).fetch_wind_forecast()
    assert "not an official imd safety warning" in res.attribution.lower()


def test_sanitize_bilingual_text_removes_stray_leading_va():
    dirty = "**Tamil:**\nவ வழங்கப்பட்ட கடல் மேல்Wபரப்பு வெப்பநிலை மற்றும் நா நாளுக்கான நேரங்களில்"
    cleaned = sanitize_bilingual_text(dirty)
    assert "வ வழங்கப்பட்ட" not in cleaned
    assert "மேல்Wபரப்பு" not in cleaned
    assert "நா நாளுக்கான" not in cleaned
    assert "வழங்கப்பட்ட கடல் மேல்பரப்பு வெப்பநிலை மற்றும் நாளைக்கான நேரங்களில்" in cleaned
